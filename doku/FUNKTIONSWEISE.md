<!-- Erstellt mit Claude Sonnet (Anthropic). -->
# Funktionsweise des Decompilers

Dieses Dokument beschreibt, wie aus einer Turbo-Pascal-`.COM`-Datei Pascal-Quelltext entsteht, und wie die
Module zusammenarbeiten. Die Compilerregeln stehen in `README.md`.

## 1. Überblick

```
PROG.COM
   │  version.py      Version erkennen (1.00 … 3.01), RTL-Tabellen wählen
   ▼
decomp.py            Kopf lesen, Code-/Datenbereich, Prozeduren, Prolog/Epilog
   │  machine.py      symbolische Z80-Maschine: Befehlsfolgen → "Items"
   ▼
structure.py         Items → if / while / repeat / for / case / goto / exit
   ▼
pasgen.py            Variablen, Typen, Speicherlayout rekonstruieren
pasgen_stmts.py      Ausdrücke und Anweisungen als Pascal-Text
ptrs.py              Zeigeranalyse (getmem, Heap-Records)
   ▼
main.py              Feinabstimmung, Typen/Records ausgeben, Quelltext zusammensetzen
listing.py           (optional) kommentiertes Assemblerlisting
```

`main.decompile(data)` ruft die Stufen in dieser Reihenfolge auf und liefert `(quelltext, gen)`.

## 2. Aufbau eines Turbo-Pascal-3-Programms

Ein `.COM`-Programm hat diese Gestalt (Adressen bei Ladeadresse `0100H`):

| Bereich | Inhalt |
|---|---|
| `0100H` … | Sprung, Konfigurationsdaten, Terminalanpassung, Runtime-Bibliothek (RTL) |
| Startcode | `LD SP,…`, `INITCHARIO`, `INITMEM` – hier stehen Stack-Obergrenze, Codeende, Datenanfang und Datenende |
| typisierte Konstanten | liegen aufsteigend im Code vor der ersten Prozedur |
| Prozeduren/Funktionen | jede mit Prolog (Parameter vom Stack in feste Adressen) und Epilog (Ergebnis in `HL`) |
| Hauptprogramm | zuletzt, ab der Adresse im `JP` hinter dem Startcode |
| Daten | im oberen Speicher, absteigend ab `Datenende − 0x88`; Globale zuerst, dann je Prozedur Ergebnis, Parameter, 8 Byte WITH-Reserve und Lokale |

Es gibt keinen Stack-Rahmen: Variablen haben **feste Adressen**. Die Größe einer Variablen ergibt sich aus der
Lücke zur nächsten (das nutzt `size_blobs`).

## 3. Die Stufen im Einzelnen

### 3.1 `version.py` – Version erkennen

Signatur bei `0103H` (`34 12` = TP 1.00, `CD AB` = 2.x/3.x), dann Bytes bei `0126H` für 2.00/2.01/3.00/3.01.
Daraus folgen die RTL-Tabelle (Adresse → Routinenname, erzeugt von `tools/gen_rtl.py` aus den Listings in
`tp versionen/`), die Einsprungadressen und das Layout des Startcodes. Ist die Signatur unbekannt, prüft ein
Rückfall den Startcode gegen alle Tabellen.

### 3.2 `decomp.py` – Programm zerlegen

* `analyse_header` liest aus dem Startcode `stackhi`, `codeend`, `datalo`, `datahi`.
* `find_consts` bestimmt den Bereich typisierter Konstanten (bis zum kleinsten Aufrufziel). Steht am Ende
  dieses Bereichs Code (nicht aufgerufene Prozedur), wird er dort gekürzt.
* `parse_proc` liest eine Prozedur: optional `JP body` für verschachtelte Prozeduren, `{$A-}`-Prolog
  (`PUSHVARS`), Parameterprolog (`POP IY`, `POP HL; LD (adr),HL` …), dann die Befehle bis zum Epilog. Erkannte
  Parameterformen: Byte, Integer, String, Block, Real (`STOREREAL`), Menge (`STORESET`).
* Eingebettete Daten zwischen Prozeduren (`topconst`) und Literale im Code (`skipspans`) werden gesammelt.
* Nicht aufgerufene Prozeduren (z. B. `memavail`-Hilfen) erkennt `is_dead_proc`.
* `parse_main` liest das Hauptprogramm.

### 3.3 `machine.py` – symbolische Ausführung

Die Maschine hält Registerzustand als **Ausdrucksbäume** (`HL`, `DE`, `BC`, Real-Register, Stack). Jeder Befehl
verändert diese Bäume; sobald eine Anweisung abgeschlossen ist (Zuweisung, Aufruf, Sprung), entsteht ein
**Item**. Beispiele:

* `LD HL,(adr)` → `('v', adr)`; `LD L,(HL); LD H,0` → `('ld1', …)`.
* `CALL <RTL>` → je nach Routine Ausdruck (`LENGTH`, `POS`, `MULTINT` …), Anweisung (`seek`, `fillchar` …)
  oder Ein-/Ausgabe (`PREPOUTPUT`, `WRITEINT` …).
* `JP`, `JR`, `CALL` auf Prozeduren → `jp`, `pcall`, `fn`.
* Befehle, die nicht zu Pascal passen (BIOS-Aufrufe, handgeschriebene Blöcke wie `NOP … JP (HL)`) werden als
  `raw`/`inline`-Block mit Assemblerkommentar ausgegeben.

### 3.4 `structure.py` – Kontrollfluss

Aus den Sprüngen werden Strukturen rekonstruiert: `if/else`, `while`, `repeat`, `for` (`FORTO`/`FORDOWNTO` mit
Schleifenende), `case` (Kette von Vergleichen, auch Bereiche), `exit`, `halt` und als Rückfall `goto` mit Marken.
`io_stmt` fasst `write`/`read`-Folgen zusammen; eine Anweisung endet beim `CHKIORES` oder beim nächsten
Ein-/Ausgabebeginn (unter `{$I-}` fehlt `CHKIORES`).

### 3.5 `pasgen.py` – Variablen, Typen, Layout

Das ist der größte Teil. Vorgehen:

1. **Zugriffe sammeln** (`analyse`): für jede Adresse Größe, Besitzer-Prozeduren, Array-Zugriffe (`arracc`),
   String-Zugriffe (`stracc`, `svwhole`), Datei-/Real-/Mengenobjekte (`objkind`), `with`-Zugriffe (`withacc`).
2. **Besitzer bestimmen** (`build_vars`): Lokale liegen unter den Parametern ihrer Prozedur, Globale darüber.
3. **Größen und Arten** (`size_vars`, `size_blobs`, `classify_blob`): aus der Lücke zum Nachbarn und den
   Zugriffen entscheidet sich `int`, `b1`, `str`, `arr` (mit Dimensionen, Elementart), `fill`, `real`, `set`,
   `text`/`file`/`ofile`, `recvar`.
4. **Typen schätzen** (`infer_types`): `char`/`boolean` für Bytes aus Vergleichen, Zuweisungen, Argumenten,
   Ausgabe; Fixpunkt-Iteration über alle Anweisungen.
5. **`with`** (`find_withs`, `conv`): Hilfsvariablen, die nur als Basis von Feldzugriffen dienen, werden zu
   `with …do`-Blöcken; Felder ergeben Records.
6. **Layout simulieren** (`layout_scope`): Variablen und Unterprozeduren werden in der absteigenden
   Reihenfolge angelegt, in der TP 3 sie vergibt. Lücken werden als `fill_n`-Füllarrays erhalten, damit die
   Adressen des Originals wieder entstehen.

### 3.6 `ptrs.py` – Zeiger

Variablen, die mit `getmem` belegt werden, und die Variablen, die ihnen zugewiesen werden, bilden Gruppen
(Union-Find). Aus Feldzugriffen `p^.feld` entstehen Heap-Records und Zeigertypen. Ziele von `getmem`/`freemem`,
die TP 3 als Zeigervariable verlangt, bekommen einen `absolute`-Alias (`pv_n: ^byte absolute $…`).

### 3.7 `pasgen_stmts.py` und `main.py` – Ausgabe und Feinabstimmung

`pasgen_stmts.py` druckt Anweisungen und Ausdrücke (`pe`, `lval`, `parg`, `pstmt`), Deklarationen
(`declvars`, `decl_body`, `rec_lines`, `const_lines`) und Kopfzeilen.

`main.decompile` ergänzt nach der Analyse Sonderfälle, die mehrere Stufen betreffen, unter anderem:

* Record-Wertparameter und große Parameter (> 255 Byte),
* Dateiparameter (`var f: text`/`file`), gepufferte Datei-Records (Datei + Zähler + Flag + 128-Byte-Puffer),
* `var`-String-Parameter und Durchreichen von Strings,
* `getmem`-Ziele und Zeigerparameter,
* geschachtelte `with`-Records und Unterrecords von Parametern,
* Feldtypen (`char`/`boolean`) aus Zuweisungen Feld := Feld,
* typisierte Konstanten, Strings als Konstanten,
* Typen vor Records ausgeben (Unterrecords zuerst) und zu lange Zeilen umbrechen (`wrap_long`, TP 3 erlaubt
  höchstens 127 Zeichen).

### 3.8 `listing.py` – Assemblerlisting

Läuft getrennt: disassembliert mit `z80dis.py` vom Startcode bis zum Codeende, behandelt Datenbereiche als
`DB`, benennt RTL-Aufrufe aus der Versionstabelle und ergänzt (wenn vorhanden) Prozedur- und Variableninfos aus
dem `Gen`-Objekt.

## 4. Werkzeuge zur Compiler-Analyse

Die Compilerregeln wurden durch Probekompilieren gewonnen:

| Datei | Zweck |
|---|---|
| `tools/z80cpm.py` | Z80-Emulator mit CP/M-BDOS/BIOS; Dateien werden über den Namen im FCB verwaltet (TP kopiert den FCB bei `{$I}`) |
| `tools/tpc.py`, `tools/tpc_inc.py` | `TURBOCOM.COM` (TP 3.00 Kommandozeile) im Emulator, Fehlertext im Klartext |
| `tools/tpi.py`, `tools/tpver.py` | interaktiver `TURBO.COM` jeder Version per Tastenfolge (`compile_v(src, version, opts, extra)`) |
| `tools/rt2.py` | Roundtrip mit Version, Datenende und Toleranzen |
| `tools/snip2.py`, `lab.py`, `vcmp.py`, `alloc.py` | kleine Quelltexte übersetzen und den erzeugten Code ablesen |
| `tools/gen_rtl.py` | RTL-Tabellen aus `tp versionen/tp-rtl_*.lst` erzeugen |

Ein typischer Arbeitsablauf bei einem neuen Fehler:

1. `python tools/parse_only.py DATEI` – scheitert die Dekompilierung?
2. `python tpdecomp/main.py -a DATEI out.pas` – Quelltext und Listing ansehen.
3. `python tools/tpc_inc.py …` – meldet TP 3 einen Fehler im erzeugten Quelltext? (Fehlertext und Zeile)
4. Kleinen Testquelltext mit `tpc_inc.py -s` schreiben, um zu klären, was TP 3 akzeptiert.
5. Regel im Decompiler ergänzen, danach alle sechs Beispiele erneut mit `rt2.py` prüfen.

## 5. Datenstrukturen im Überblick

* **Item** (aus `machine.py`): `('assign', adr, lhs, rhs)`, `('pcall', adr, ziel, args)`, `('jp', adr, ziel)`,
  `('cj', …)` (Bedingung), `('case', …)`, `('wbegin' | 'warg' | 'wline' | 'iochk' …)` und weitere.
* **Anweisung** (aus `structure.py`): Tupel `(art, adresse, …)`, siehe Kopf von `structure.py`.
* **Ausdruck**: `('k', n)` Konstante, `('v', adr)` 16-Bit-Variable, `('b', adr)` Byte, `('adr', adr)` Adresse,
  `('ld1'|'ld2', adrausdruck)` Speicherzugriff, `('add'|'adjk'|'dbl'|'succ'|'pred', …)` Adressrechnung,
  `('bin', op, l, r)`, `('un', op, x)`, `('fn', name|adr, args)`, `('sv', adr)` ganzer String, `('sk', bytes)`
  String-Literal, `('rv'|'rk'|'rfn'|'rbin'|'rcall', …)` Real, `('sset'|'setv'|'sbin', …)` Mengen.
* **`Var`**: Adresse, Größe, Art (`kind`), Besitzer, Rolle (`var`/`par`/`res`), `isvar`, Dimensionen, Record.
* **`Rec`**: Felder `{offset: größe}`, Stringfelder (`sfields`), Arrayfelder (`arrfields`), Unterrecords
  (`subrecs`), Dateifelder (`filefields`).
