# Turbo-Pascal-Decompiler (CP/M-80, TP 1.00 – 3.01)

Dokumentation: [Benutzerhandbuch](doku/BENUTZERHANDBUCH.md) · [Funktionsweise](doku/FUNKTIONSWEISE.md) · [Stand der Arbeit](doku/STAND.md)

Ziel: aus TP-COM-Dateien Pascal-Quelltext erzeugen, der mit Turbo Pascal wieder denselben Maschinencode liefert.

Alles hier stammt von - claude sonnet 5.5 -

## Aufruf

```
python tpdecomp/main.py PROG.COM [PROG.PAS]     # dekompilieren
python tpdecomp/main.py -h                      # Hilfe
python tpdecomp/main.py -a PROG.COM PROG.PAS    # zusaetzlich kommentiertes Assemblerlisting PROG.ASM (-A: nur Listing)
python tools/rt2.py PROG.COM [PROG.PAS]         # Roundtrip: dekompilieren, mit passender TP-Version neu uebersetzen, vergleichen
python tools/parse_only.py                      # alle Beispiele nur dekompilieren (Fehlerbericht)
python tools/batch.py                           # alle Beispiele mit Roundtrip
```

## Aufbau

| Pfad | Inhalt |
|---|---|
| `tools/z80cpm.py` | Z80-Emulator mit CP/M-BDOS/BIOS (`cpm.exe` ist nicht skriptbar) |
| `tools/tpc.py` | `TURBOCOM.COM` (TP 3.00 Kommandozeile) im Emulator, Fehlertexte im Klartext |
| `tools/tpc_inc.py` | Verzeichnis (Hauptdatei + `*.INC`) oder Einzelquelltext mit `TURBOCOM.COM` uebersetzen, Fehlertext im Klartext |
| `tools/split_inc.py` | zu grossen Quelltext (TP-Editorpuffer, "File too big") in `{$I NAME.INC}`-Dateien aufteilen; `rt2.py` nutzt das ab ca. 24 KB selbst |
| `tools/tpi.py`, `tools/tpver.py` | interaktiver `TURBO.COM` jeder Version per Tastenfolge (`compile_v(src, '100'..'301')`) |
| `tools/snip2.py`, `lab.py`, `vcmp.py`, `alloc.py` | Werkzeuge, um Compilerverhalten abzulesen (Code zu Testquelltext) |
| `tools/gen_rtl.py` | erzeugt `tpdecomp/rtl_tables.py` aus `tp versionen/tp-rtl_*.lst` |
| `tpdecomp/version.py` | Versionserkennung (wie `terminal_info2.pl`) |
| `tpdecomp/machine.py` | symbolische Z80-Maschine: Code zu Ausdruecken/Items |
| `tpdecomp/structure.py` | Items zu if/while/repeat/for/case/goto/exit |
| `tpdecomp/pasgen.py`, `pasgen_stmts.py` | Variablen/Typen/Layout, Ausdruecke, Anweisungen, Ausgabe |
| `tpdecomp/decomp.py` | Kopf, Prozeduren, Prolog/Epilog |

## Compilerregeln (durch Probekompilierung ermittelt)

* Daten ab `datahi - 0x88` abwaerts: Globale, dann je Prozedur Ergebnis, Parameter, 8 Byte WITH-Reserve, Lokale.
* `{$A-}`: PUSHVARS/POPVARS-Rahmen.
* Typisierte Konstanten liegen aufsteigend im Code vor der ersten Prozedur.
* Real: 6 Byte, Mantisse wird abgeschnitten (nicht gerundet). Dateivariablen: text/typisiert 176, untypisiert 48 Byte.
* Zeilen max. 127 Zeichen. 2.00 und 2.01 sind in COM-Dateien nicht unterscheidbar (gleiche Adressen).
* Nicht vergleichbar (Konfiguration): Installationsbereich nach dem Copyright-Text bis `DelayHL`, `JP Z,TPCompiler`, Restpuffer hinter dem Code.

## Stand

Byte-identischer Roundtrip (SOLITAIR mit der Toleranz fuer `PREPINPLINE`): `SOLITAIR.COM`, `tp samples/retc.com`, `setc.com`, `SUPDIR.COM`, `zdir.com`, `totape.com`, `rafquick.com`.

Offen:
* `TPTERM.COM`: Blockzuweisung String/Array (Fehler 62), Typangleichung unvollstaendig.
* Parsing/Ausgabe (Stand 2026-11-30):
  * `readcass`: `CALL F3F8H` (Carry-Rueckgabe) gefolgt von `LD (HL),A`; sollte als zusammenhaengender Inline-Block ausgegeben werden.
  * `tinst`: dekompiliert und übersetzt fehlerfrei, aber nicht byte-identisch (siehe `doku/STAND.md`).
  * `dos-in` (leerer Stack), `dos-out` (READLINE): unveraendert. `rafquick` ist jetzt byte-identisch (siehe `doku/STAND.md`).
* Unbekannte Aufrufziele ausserhalb des Programms (BIOS, Basis nicht fix) werden als `inline(...)` mit Assembler-Kommentar ausgegeben; `CALL 0005H` als `bdos(fn,de)`.
* TP 1.00 / 2.x: Roundtrip noch nie gelaufen; Datenende bei 1.x/2.x ist Annahme (`stackhi + 0x80`).
* `read(kbd,c)`: Das Original `SOLITAIR.COM` ruft `PREPINPLINE`, unser TP 3.00 aus demselben Quelltext (`tp samples/SOLITAIR.PAS`) `PREPINPTEXT` (andere 3.00-Fassung). `rt2.py` toleriert diese Abweichung; `Byte-identisch` gilt damit bis auf diese Aufrufadresse.
* Bezeichner nur Praefix + Zaehler (`var_1`, `proc_2`); Lesbarkeit spaeter.
* Weitere Compilerregeln (aus SUPDIR): TP 3 setzt nach Datei-Ein/Ausgabe `CHKIORES` nur unter `{$I+}` (Ausgabe schaltet `{$I-}`/`{$I+}` je Aufruf um); `bdos(f,x)` ohne zweites Argument erzeugt kein `EX DE,HL`; `bdoshl` liefert 16 Bit; Literal an Char-Array/String = Blockkopie `LD HL,lit;LD DE,var;LD BC,n;LDIR` mit eingebettetem Literal; String-Parameter verschiedener Laenge brauchen `{$V-}`; Zeilen max. 127 Zeichen (Umbruch bei 120).
* Weitere Compilerregeln (aus zdir): Variablen und Unterprozeduren eines Bereichs werden in absteigender Adressreihenfolge gemischt angelegt (globale Variable zwischen zwei Prozeduren moeglich); eine Prozedur ohne eigene Daten belegt 8 Byte Reserve; Literale, die von verschachtelten Prozeduren benutzt werden, liegen als typisierte Konstanten im Code der aeusseren Prozedur; `absolute`-Variablen (`$5C` FCB, `$5D`, `readln` an `$80`) erzeugen `LD HL,(adr)`, `mem[adr]` dagegen `LD HL,adr; LD L,(HL)`; das Laengenbyte eines Strings wird als `mem[adr] := n` geschrieben; Record-Wertparameter > 255 Byte (Zaehler + Array of string[13]).
* Weitere Compilerregeln (aus totape): Aufrufe in den Speicher ausserhalb des Programms (BIOS, `LD HL,ret; PUSH HL; ...; JP (HL)`) werden samt Auswertung von A/Carry als ein `inline`-Block ausgegeben; `blockread`/`blockwrite` haben unter `{$I-}` kein `CHKIORES`; ein `var`-Parameter, der nur an `move` geht, ist ein benannter Array-Typ (`array[0..n-1] of byte`), und die uebergebenen Variablen erhalten genau diesen Typ (Rest = Fuellbytes); Zeichen aus `absolute`-Arrays als `a[i]` (`a: array[1..36] of char absolute $5C`); `write(chr(p[i]))` fuer Bytes aus Puffern; Lokale einer Prozedur liegen immer unterhalb ihrer Parameter; `JP a -> JP b -> Ende` ist ein verschachteltes `if/else`, kein `exit`.
