<!-- Erstellt mit Claude Sonnet (Anthropic). -->
# Stand der Arbeit (2026-12-01)

## Ergebnisse

| Programm | Dekompilierung | Roundtrip |
|---|---|---|
| `SOLITAIR.COM` | ja | byte-identisch (mit Toleranz `PREPINPLINE`) |
| `tp samples/retc.com`, `setc.com` | ja | byte-identisch |
| `tp samples/SUPDIR.COM` | ja | byte-identisch |
| `tp samples/zdir.com` | ja | byte-identisch |
| `tp samples/totape.com` | ja | byte-identisch |
| `tp samples/tinst.com` | ja | **byte-identisch** (TP 3.00, Quelltext ca. 2400 Zeilen über `{$I}`-Dateien) |
| `tp samples/TPTERM.COM`, `readcass.com` | ja | nicht geprüft / offen |
| `tp samples/rafquick.com` | ja | byte-identisch |
| `GINST10.COM` (TP 2.00), `GINST11.COM` (TP 3.01) | ja | **byte-identisch** |
| `GINSTC10.COM` (TP 2.00), `GINSTC11.com` (TP 3.01) | ja | **byte-identisch** (über `{$I}`-Dateien) |
| `dos-in.com` (TP 2.00) | ja | **byte-identisch** |
| `dos-out.com` (TP 2.00, Start `6000H`) | ja | **byte-identisch** |

Die vierzehn byte-identischen Programme wurden zuletzt am 2026-12-07 nach allen Änderungen geprüft.

## Neu seit dem Stand vom 2026-11-30

**Werkzeuge**

* Hilfe (`-h`) und Assemblerlisting (`-a`, `-A`) in `main.py`; neues Modul `listing.py` mit Variablentabelle.
* `tools/split_inc.py` (Quelltext in `{$I}`-Dateien teilen), `tools/tpc_inc.py` (Übersetzen mit Fehlertext).
* `tools/z80cpm.py`: Dateien werden über den Namen statt über die FCB-Adresse geführt (TP kopiert den FCB bei
  `{$I}`; vorher lieferte jedes Include sofort Dateiende).
* `tools/tpver.py`/`rt2.py`: Include-Dateien werden durchgereicht, `rt2.py` teilt große Quelltexte selbst.

**Decompiler** (alles ausgelöst durch `tinst.com`)

* `NOP … JP (HL)` als Inline-Block; Konstanten zwischen Prozeduren (`topconst`); nicht aufgerufene Funktion
  am Anfang (`is_dead_proc`).
* Parameter: Real (`STOREREAL`) und Menge (`STORESET`); Funktionen mit Real-Ergebnis (`rcall`).
* `case` mit Bereichsketten (`JP C`) und Einzelwert nach Bereichen.
* Ein-/Ausgabe: Anweisungsende ohne `CHKIORES`.
* Zeiger: `getmem`/`freemem`-Ziele als `absolute`-Zeigeralias, Zeiger-Wertparameter mit `with p^ do`.
* Strings: Längenbyte (`s[0]` als `#0`, Index `ord(s[0])`), ganzer String auf Byte-Feld, `array of string`,
  absolute Strings (`absolute $80`), String-Konstanten, Durchreichen von `var`-String-Parametern.
* Typen: Real-Parameter, `set of char`, `var`-Byte-Parameter als `boolean`/`char`, Byte-Funktion als Zeichen
  (`chr(func)`), Boolean-Index (`ord(b)`), `addr(x)` für Adressen an Integer-Parameter.
* Records: gepufferter Datei-Record, Stringfelder in `with`-Records, geschachtelte `with`-Records
  (Unterrecords vor Aussen-Records ausgeben), gemeinsame Feldtypen je Record.
* Dateiparameter vom Typ `file` über benannten Typ (TP 3 erlaubt `file` bei `var`-Parametern nicht direkt).
* Variablenzuordnung: Lokale verschachtelter Prozeduren, Prozeduren ohne Kopfdaten.
* Zeilenumbruch auch an Strichpunkten (Prozedurköpfe über 127 Zeichen).

## rafquick (2026-12-01)

`rafquick.com` ist ein Programm mit viel handgeschriebenem Code (`inline(...)` mit Port-E/A `IN`/`OUT (C),r`
und `INI`/`OUTI`-Ketten). Folgende Änderungen waren nötig:

* `machine.py`: RTL-Hilfsroutinen, die nur über `inline` erreichbar sind (`HEXW`, `HEXB`, `TOUPPER`,
  `PRINTH`, `PRINT`, `OUTSTRING`, `NEWLINE`, `SCONOUT`, `SCONINP`), erzeugen einen Inline-Block statt eines Fehlers.
* `machine.py`: `handcode()` erkennt handgeschriebenen Code (Port-Befehle, Blockbefehle, `LD A,(nn); LD C,A; LD B,..`) und fasst
  ihn bis zum Ende des Blocks zusammen (vor `RET`, vor einem `JP` oder RTL-Aufruf, vor dem Ende einer `for`-Schleife).
* `structure.py`: Eine leere Warteschleife (`CALL keypressed; JP Z,selbst`) wird als `repeat … until` mit leerem
  Rumpf erkannt (vorher Endlosrekursion).
* `structure.py`: Ein Sprung ans Prozedurende, der den letzten Anweisungen eines `case`-Arms folgt und direkt vor dem Test
  des nächsten Arms steht, ist das Armende des `case`, kein `exit` (`ctx.armends`).

## inline-Blöcke mit Variablennamen (2026-12-01)

Bei `inline(...)`-Blöcken stehen für Befehle mit 16-Bit-Adressoperanden, die auf eine Variable zeigen
(`LD HL,(nn)`, `LD (nn),HL`, `LD A,(nn)`, `LD (nn),A`, `LD rp,nn` mit Datenadresse, `LD BC/DE/HL/SP,(nn)` mit `ED`-Präfix),
der Variablenname statt `$lo/$hi`; der Kommentar zeigt ebenfalls den Namen:

```
$2A/var_9            (* LD HL,(var_9) *)
```

Liegt die Adresse mitten in einer Variablen, steht `name+offset`. TP 3 akzeptiert beide Formen in `inline`
(geprüft mit einer Testübersetzung, byte-identischer Code). Sprungziele (`JR`, `DJNZ`, `JP`, `CALL`) bleiben Adressen,
weil `inline` keine Marken kennt. Umgesetzt in `pasgen_stmts.py` (`inline_ref`, `inline_name`).

## GINST*.COM (2026-12-06)

Vier neue Programme: `GINST10`/`GINSTC10` (TP 2.00) und `GINST11`/`GINSTC11` (TP 3.01). `GINSTC*` sind die größeren Fassungen
(ca. 23 KB), `GINST*` die kleinen (ca. 11 KB). Alle vier dekompilieren und übersetzen jetzt fehlerfrei mit der jeweiligen Version.
Änderungen:

* `version.py`: Kennung `A2 42` bei `0126H` ist **TP 3.01** (vorher als 3.00 erkannt; die RTL-Adressen sind andere).
* `decomp.py`: Nicht aufgerufene Prozeduren/Funktionen zwischen den Konstanten und der ersten benutzten Prozedur werden erkannt
  (`is_dead_proc`, `plausible_code`): `memavail`/`maxavail`-Hilfen, Funktionen mit Real-Ergebnis, Prozeduren mit `POP IY`-Prolog. Ein
  zweites `RET` direkt hinter einer Funktion gehört nicht zu den Konstanten.
* `machine.py`: TP 2.x kennt `PREPFO` nicht; typisierte Dateien werden dort mit `PREPOUTTEXT; LD HL,var; CALL WRITEFO` bzw.
  `PREPINPTEXT; …READFO` geschrieben/gelesen.
* `pasgen.py`: Adressen von strukturierten Variablen im Rechenausdruck als `addr(x)`.
* `pasgen_stmts.py`: Dateielement und gelesene Variable einer typisierten Datei bekommen denselben benannten Typ; Real-Konstante
  steht bei `+`/`*` links (`2.0 * (x shr 1)`), Ganzzahlausdruck als Operand wird geklammert.
* TP 1.x/2.x kennt **kein `exit`**: es wird `goto lab_n` mit einer Endmarke am Prozedurende ausgegeben.
* TP 1.x/2.x erlaubt höchstens **zwei verschachtelte `with`** (Fehler 97): `with a do with b do` wird zu `with a.b do`.
* `main.py`: `move(textdatei, var, 176)`: die Variable ist ebenfalls eine Textdatei.
* `tools/parse_only.py`, `tools/batch.py`: `SOLITAIR.COM` liegt jetzt in `tp samples/`.

Noch nicht identisch:

* In `GINST11` (und `GINSTC11`) steht im Original hinter der nicht aufgerufenen Funktion mit Real-Ergebnis (`func_3`) ein
  **zweites `RET`** (`C9 C9`), das TP bei unseren Testübersetzungen nicht erzeugt. Dieselbe Doppel-`RET`-Stelle gibt es in `tinst.com`
  (bei `2145`). Der Auslöser ist ungeklärt; mit einfachen Funktionen mit `real`-Ergebnis (auch nicht aufgerufen, auch mit `exit`)
  entsteht es nicht. Vermutlich hängt es an einer Quelltextkonstruktion, die im Original zwischen den Funktionen stand
  (z. B. ein Kommentar oder leere Anweisung), die der Decompiler nicht kennt.
* Dadurch verschieben sich alle späteren Adressen und die Datenadressen.

## dos-in / dos-out (2026-12-06)

Beide sind TP 2.00 und lesen/schreiben CP/M-Verzeichniseinträge (32 Byte) über ein **absolutes Array** bei `$4000` bzw. `$4A00`.
`dos-in.com` ist jetzt byte-identisch, `dos-out.com` übersetzt fehlerfrei, ist aber noch nicht identisch.

Änderungen:

* `machine.py`: Operand einer Real-Konstante nach einer Real-Operation (`POP HL; POP DE; POP BC` ohne vorangehendes `EXX`) – vorher
  `stack leer`. `PREPOUTTEXT`/`PREPINPTEXT` als typisierte Datei-Ein/Ausgabe bei TP 2.x. Standardgeräte (`kbd`, `aux` …) haben bei
  TP 2.x andere Adressen (`kbd=BEH`, `trm=BBH`, `lst=C1H`, `aux=C4H`, `usr=C7H`).
* `pasgen.py`: `topoff` – die erste Variable liegt bei TP 1.x/2.x **0x84**, bei TP 3.x **0x88** unter dem Datenende (`decomp.py`,
  Eigenschaft `topoff`). `memw` gibt es in TP 2/3 nicht: 16-Bit-Zugriffe sind absolute Integer-Variablen bzw. `array[lo..255] of integer
  absolute …`.
* `main.py`: Blockkopien aus/in `feste Basis + (i-1)*32` bilden ein **absolutes Array** (`absarr_n: array[1..255] of rec_n absolute $4000`);
  die an der Kopie beteiligten Variablen (z. B. die 8 Variablen des Verzeichniseintrags) werden zu einem Record zusammengefasst
  (`mergedrec`, `early_embedded`). Dazu gehören auch Blockkopien String → Array-Element.
* `pasgen_stmts.py`: Real-Ausdrücke: der **zuerst geladene** (gesicherte) Operand ist der **linke** Operand im Quelltext; vorher falsch herum.
  `a + b + c + d` ist linksassoziativ; Konstanten bei `+`/`*` stehen links. Neues Werkzeug `tools/first_diff.py` zeigt die erste
  inhaltlich abweichende Anweisung nach dem Übersetzen.
* `tools/rt2.py`: Programme mit eigener Startadresse (`dos-out`: `6000H`) werden mit der Option `S` übersetzt; vom Installationsprogramm
  eingepatchte Stellen in der Runtime (z. B. `JP 0172H` in `dos-in`) werden beim Vergleich übernommen.

Offen bei `dos-out`: Das Verzeichniseintrag-Record hat im Original an Offset 0 ein einzeln angesprochenes Byte (`mem[$4000+(i-1)*32]`)
und gleichzeitig Indexzugriffe auf dasselbe Feld; die Feldaufteilung (`mergedrec`, `cuts`) ist dort noch nicht richtig. Die Abtrennung
der Einzelbytes ist in `main.py` mit `allow_single = False` abgeschaltet, weil sie Indexzugriffe auf dasselbe Feld bricht.

## dos-out (2026-12-07): byte-identisch

`dos-out.com` wird jetzt vom Decompiler selbst byte-identisch rekonstruiert. Änderungen:

* `main.py` (Blockkopie-Layout): Feldanfänge aus Feldenden, Einzelbyte-Zugriffe am Feldanfang und Indexzugriffe über die Variable. Wird dasselbe Feld direkt als Einzelbyte (`absarr[i].f`) und über die Variable mit Index (`var.f[i]`) benutzt, entsteht ein **Varianten-Record** (`case integer of 0: (...); 1: (ovl_n: array[..] of char); 2: (pad; ovl_m: array[1..7] of integer)`); `r.overlay`. Ein 2-Byte-Index über die Variable ergibt eine Integer-Variante.
* `pasgen.py`/`pasgen_stmts.py`: `ovname`; Zugriffe über die Variable verwenden die Variante.
* TP 2.x: Füllbytes bis `datalo` (unterhalb der untersten globalen Variable); eine Prozedur ohne eigene Daten reserviert bei TP 2.x nur 4 Byte statt 8.
* `tools/rt2.py`: Daten der Runtime-Bibliothek bis zum Startcode, die im Original vom Standard-`TURBO.COM` abweichen (Zeiger des Editorpuffers, Name der Quelldatei), werden aus dem Original übernommen.
* `tools/first_diff.py` nimmt als dritten Parameter einen eigenen Quelltext.

Byte-identisch sind damit neun Programme: SOLITAIR, retc, setc, SUPDIR, zdir, totape, rafquick, dos-in, dos-out.

## tinst (2026-12-07): Zwischenstand

`tinst.com` war an diesem Tag zunächst noch nicht identisch (erste Abweichung bei `5588`, vorher `2145`/`47C0`); der Verlauf steht unten.
Änderungen:

* Nie aufgerufene verschachtelte Prozeduren, deren Adresse nur gespeichert wird (`LD HL,nn; LD (var),HL` / `PUSH HL`), werden erkannt und als `addr(proc_n)` ausgegeben (`decomp.py`: `find_consts`, `addr_use`).
* Ein einzelnes `RET` hinter einer Prozedur ist eine nicht aufgerufene leere Prozedur (das früher ungeklärte Doppel-`RET`).
* `{$W n}`: die With-Reserve (2*n Byte, Standard 8) wird je Prozedur aus den Abständen abgeleitet (`infer_procres`), auch für Prozeduren ohne Kopfdaten und mit Kindern ohne Kopf; `{$W}` wird je `{$I}`-Datei wiederholt.
* Typisierte Konstanten zwischen Prozeduren werden vor der benutzenden Prozedur als `const` deklariert.
* Dateiparameter vom Typ `file of T` (benannter Typ), Stringelemente `file of string[n]`.
* Stringfelder in with-Records: die Länge aus `STORESTRING` (`LD B,n`) gilt vor dem Abstand zum nächsten Feld.
* Record-Variable, die um ein Füllbyte länger ist als das Dateielement, behält die Elementgröße.
* Neues Werkzeug `tools/addrdelta.py PROG.COM`: Abweichung der Datenadressen zwischen Original und Übersetzung je Variable.

Danach (gleicher Tag) wurde `tinst.com` **byte-identisch**:

* `with`-Temporäre: dieselbe Hilfsvariable dient im Original für `with par do` und `with par.feld do`. `conv` vergibt dafür eine virtuelle Nummer je with-Ziel (`withaddr`, `subst_v`); `withrec` ist damit je Anweisung statt je Variable.
* `concat(#a,#b) + 'text'` für `#a+#b+'text'`; Byte-Parameter + Konstante in `write` als `ord(par) + 1:w` (TP wertet dann erst nach `PREPOUTPUT` aus).
* `case`: Bereichsarm direkt nach einem Einzelwert (`ADD HL,DE; LD DE,lo; LD BC,n ...`) und Sprung ans Ende des Arms vor dem `else`-Teil (`armends`).
* Typisierte String-Konstante nimmt die Länge des Ziels aus `STORESTRING` (`string[20] = 'TURBO.'`).
* Adresse einer Integer-Variablen an Integer-Wertparameter: `addr(var)`.
* Layout: Prozedur ohne Kopfdaten mit Kind, dessen Parameter oberhalb der eigenen Variablen liegen (`layout_scope`); Reserve für kopflose Prozeduren aus der Lücke (`infer_procres`).
* `rt2.py`: `LD BC,0000` statt `LD BC,FF00` im Startcode (andere Compilerfassung von `tinst`) wird übernommen.

Byte-identisch sind damit zehn Programme: SOLITAIR, retc, setc, SUPDIR, zdir, totape, rafquick, dos-in, dos-out, **tinst**.

## GINST* (2026-12-07): alle vier byte-identisch

* `{$W n}` gilt auch bei TP 2.x (Reserve 2*n Byte); die Reserve der obersten Ebene folgt aus dem Kopf der ersten Funktion bzw. der obersten Variablen. Eine datenlose Prozedur reserviert bei TP 2.x 4 Byte nur, wenn `{$W}` 8 ist, sonst die eingestellte Reserve.
* TP 1.x/2.x: `exit` auch im Hauptprogramm als `goto` auf eine Endmarke; `with a do with b do` wird nur zusammengezogen, wenn der Rumpf nicht auf Felder des äußeren Records zugreift.
* Nie aufgerufene verschachtelte Prozedur direkt hinter dem Sprung am Prozedurkopf (`JP`, dann Code) wird als Prozedurzeiger-Ziel erkannt (`find_consts`).
* `tools/rt2.py`: `LD BC,0000` statt `LD BC,FF00` im Startcode (Installationsfassung) wird für TP 2.x und 3.x übernommen.

Byte-identisch sind damit vierzehn Programme: SOLITAIR, retc, setc, SUPDIR, zdir, totape, rafquick, dos-in, dos-out, tinst, GINST10, GINST11, GINSTC10, GINSTC11.

## Offene Punkte

1. `tinst.com` ist identisch (siehe oben).
2. `TPTERM.COM` ist identisch (siehe Abschnitt TPTERM).
3. `readcass` ist identisch (siehe Abschnitt readcass).
4. `dos-out`: siehe Abschnitt dos-in/dos-out.
5. TP 1.00 und 2.x: Roundtrip nie gelaufen; Datenende ist Annahme.
6. Namen sind nur Präfix + Zähler.
7. `tinst.pas` ist größer als der TP-Editorpuffer; es lässt sich nur über `{$I}`-Dateien oder `TURBOCOM`
   übersetzen.

## Bekannte Eigenheiten der Compiler-Version TP 3.00

Zusätzlich zu `README.md`:

* `getmem`/`freemem` verlangen eine Zeigervariable (Fehler 28), kein `integer`.
* `var`-Parameter brauchen einen Typbezeichner (Fehler 36); `file` muss über einen benannten Typ laufen.
* Ein String-Längenbyte `s[0]` ist ein `char`: zuweisen mit `#0`/`chr(n)`, als Index `ord(s[0])`.
* Ein Boolean-Wert ist als Array-Index nicht zulässig; `ord(b)` verwenden.
* `addr(x)` ist mit Integer-Parametern verträglich, nicht mit Zeigertypen.
* `{$I name}` ohne Endung sucht `name` (nicht `name.PAS`); mit `.INC` angeben.
* Der Editorpuffer fasst nur etwa 24 KB Quelltext ("File too big"); mit `{$I}`-Dateien lässt sich ein größeres Programm übersetzen (beobachtet bei `tinst`).

## TPTERM (2026-12-07)

TPTERM.COM ist byte-identisch (15 identische Programme). blockread/blockwrite mit konstanter Satzanzahl k: die Variable ist ein Record von 128*k Byte, die darin liegenden Variablen sind seine Felder; die Feldgroesse des letzten Feldes folgt der Blockkopie-Laenge (`g.copies`) bzw. der Feldgroesse (`rec_lines`). Offen: readcass.

## readcass (2026-12-07)

readcass.com ist byte-identisch (16 identische Programme, alle Beispiele). Aenderungen: `LOADCHARARR` traegt die Laenge B (`('sv', adr, B)`), with-Felder werden damit `array[1..B] of char`; Zeiger an Integer-Wertparameter als `ord(p)`; Byte-Funktionsergebnis in Boolean-Variable -> Typ boolean; absarr-Namen pro Lauf eindeutig.

## QTITRIS und Ausgabeformat (2026-12-09)

* QTITRIS.COM (TP 3.01) ist byte-identisch (17 identische Programme). Aenderungen: Stringfelder in Array-Records (`classify_blob`), Array als ganzes Dateielement -> benannter Array-Typ (`ofiletype`, `tname`).
* Ausgabe: jede `.pas` beginnt mit zwei Kommentarzeilen (Turbo-Pascal-Version, Speicherende/Stack-Obergrenze); Leerzeilen zwischen type/const/var/label, Prozeduren, Funktionen und Hauptprogramm (`blank_sections` in `main.py`).
* Roundtrip-Lauf ueber alle Programme: Ordner `roundtrip_lauf_20261209/` (`befehle.sh`, `start.sh`, je Programm `.pas`, `.asm`, `.rt.pas`, Logs).
* Python-Pfad auf diesem Rechner: `C:/Users/VolkerPohlers/AppData/Local/Python/bin/python.exe` (`python` aus der Bash findet nur den Store-Alias).

## Werkzeuge und Ausgabe (2026-12-11)

* `tools/rt2.py`: `[rt2]`-Protokoll mit Version, Compileroptionen, Tastenfolge und den Angleichungen (Stellen aus dem Original); `tools/tpver.py` hat dazu `keys_for(opts)`.
* `tools/rawdiff.py`: Roundtrip ohne Angleichungen. Fuer `tinst.com` bleiben nur Installationsbereich (0153-01C8) und `LD BC` bei 20EA; `ENDOFFILET`/`PREPINPTEXT` stimmen mit dem Original ueberein.
* Zeilenenden: `split_inc.py`, `rt2.py` (Ablage `_inc`, `.rt.pas`) und `main.py` (`PROG.PAS`) schreiben CRLF (CP/M); auf der Standardausgabe bleibt LF.
* Roundtrip-Ablage tinst: `roundtrip_tinst_20261211/` (Original- und neu erzeugtes Binary, Quelltexte, Logs, `befehle.sh`).
* TINST2 wurde als fehlerhaftes Sample aus allen Listen und Ordnern entfernt.
