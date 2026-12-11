<!-- Erstellt mit Claude Sonnet (Anthropic). -->
# Benutzerhandbuch – Turbo-Pascal-Decompiler

Der Decompiler liest eine mit **Turbo Pascal 1.00 bis 3.01** erzeugte CP/M-80-`.COM`-Datei und erzeugt daraus
Pascal-Quelltext. Das Ziel ist ein Quelltext, den Turbo Pascal wieder in **denselben Maschinencode** übersetzt
(„Roundtrip“). Optional entsteht ein kommentiertes Z80-Assemblerlisting.

Voraussetzung: Python 3 (getestet mit 3.14). Es sind keine weiteren Pakete nötig. Alle Befehle werden im
Projektverzeichnis ausgeführt.

## 1. Schnellstart

```powershell
python tpdecomp/main.py SOLITAIR.COM SOLITAIR.PAS
```

Ohne zweites Argument geht der Quelltext auf die Standardausgabe. Mit `-h` erscheint die Hilfe:

```powershell
python tpdecomp/main.py -h
```

## 2. Kommandozeile

```
python tpdecomp/main.py [Optionen] PROG.COM [PROG.PAS]
```

| Argument / Option | Wirkung |
|---|---|
| `PROG.COM` | zu dekompilierende Datei |
| `PROG.PAS` | Ausgabedatei für den Pascal-Quelltext (ohne Angabe: Standardausgabe) |
| `-h`, `--help`, `-?` | Hilfe anzeigen |
| `-a`, `--asm [DATEI.asm]` | zusätzlich ein Assemblerlisting schreiben. Ohne Dateiname: wie die `.pas`-Datei (bzw. `.com`), Endung `.asm` |
| `-A`, `--asm-only [DATEI.asm]` | nur das Listing erzeugen, kein Pascal-Quelltext |

Beispiele:

```powershell
python tpdecomp/main.py -a "tp samples/zdir.com" zdir.pas      # erzeugt zdir.pas und zdir.asm
python tpdecomp/main.py -A "tp samples/tinst.com" tinst.asm    # nur Listing
```

Rückgabewerte: `0` = Erfolg, `1` = Datei fehlt oder Dekompilierung gescheitert, `2` = falsche Aufrufparameter.

Scheitert die Dekompilierung mit `-A`, erzeugt das Programm trotzdem ein Listing (dann ohne Prozedur- und
Variablenangaben) und gibt auf stderr einen Hinweis aus.

## 3. Das Assemblerlisting

Das Listing steht in `listing.py` und ist von der Pascal-Erzeugung unabhängig. Es enthält:

**Kopf**

* erkannte Turbo-Pascal-Version (bei 2.00/2.01 mit Hinweis, dass beide nicht unterscheidbar sind),
* Dateigröße und Dateiende,
* Startcode, Programmcode, typisierte Konstanten, Hauptprogramm,
* Anzahl der Prozeduren/Funktionen, Codeende und nächste freie Adresse,
* Datenbereich, Stack-Obergrenze, Speicherende (Datenende),
* Anzahl der `{$A-}`-Prozeduren,
* benutzte RTL-Routinen mit Häufigkeit.

**Variablentabelle** (nur wenn die Dekompilierung gelang): Adressbereich, Größe, Pascal-Name, Art
(Variable/Parameter/Ergebnis), Besitzer (global oder Prozedur) und ermittelter Typ.

**Code**: je Zeile Befehl, Adresse, Hex-Bytes und ein Kommentar. Aufrufe der Runtime sind benannt
(`; RTL: GTINT`), BDOS-Aufrufe und externe Ziele sind markiert, Zugriffe auf Variablen tragen den Namen
(`; var_3`, bei Offsetzugriffen `var_5+4`). Prozeduren haben Köpfe mit Name, Parametern und Ergebnisadresse.
Eingebettete Daten stehen als `DB` mit ASCII-Spalte.

Nicht aufgelistet werden die Runtime-Bibliothek (`0100H` bis zum Startcode) und der Rest hinter dem Code.

## 4. Roundtrip prüfen

```powershell
python tools/rt2.py PROG.COM [PROG.PAS]
```

`rt2.py` dekompiliert, übersetzt den Quelltext mit der **zur Datei passenden Turbo-Pascal-Version** im
Emulator und vergleicht die Bytes mit dem Original. Ausgabe: `IDENTISCH` oder `abweichend` mit den ersten
Abweichungsadressen.

Nicht verglichen werden Bereiche, die durch die Installation verändert sein können (Terminalanpassung nach
dem Copyright-Text, `JP Z,TPCompiler`, Puffer hinter dem Code). Bei `SOLITAIR.COM` wird eine bekannte
Abweichung toleriert (`PREPINPLINE` statt `PREPINPTEXT`, andere 3.00-Fassung).

Ist der Quelltext größer als etwa 24 KB, teilt `rt2.py` ihn selbst in `{$I}`-Dateien auf, weil der
Editorpuffer von Turbo Pascal sonst „File too big“ meldet.

Weitere Befehle:

| Befehl | Zweck |
|---|---|
| `python tools/rawdiff.py PROG.COM [N] [NEU.COM]` | Roundtrip **ohne** die Angleichungen von `rt2.py`: listet alle Rohabweichungen (Adresse, Original, neu); optional wird das erzeugte Binary gespeichert |
| `python tools/parse_only.py [DATEIEN]` | nur dekompilieren, Fehler je Programm anzeigen (schreibt nach `out/`) |
| `python tools/batch.py [DATEIEN]` | alle Beispiele mit Roundtrip, Kurzbericht |
| `python tools/tpc_inc.py "VERZEICHNIS"` | Verzeichnis (Hauptdatei + `*.INC`) mit `TURBOCOM.COM` übersetzen, Fehlertext im Klartext |
| `python tools/tpc_inc.py -s "program t; begin end."` | einzelnen Quelltext übersetzen (`\n` steht für Zeilenwechsel) |
| `python tools/split_inc.py PROG.PAS [ZIELVERZ] [MAXBYTES]` | Quelltext in `{$I NAME.INC}`-Dateien aufteilen |

### Protokoll von rt2.py

`rt2.py` schreibt Zeilen mit dem Praefix `[rt2]`: erkannte Turbo-Pascal-Version (Kennung, Compiler-Verzeichnis unter `tp versionen/`), Startcode, Datenende, Stack-Obergrenze, `{$W}`, Compileroptionen (`end` = Datenende, `start` nur bei abweichender Startadresse), die an `TURBO.COM` getippte Tastenfolge (`NWT`, `O`/`E` Endadresse, `O`/`C` com-Datei, `C` Compile, `Q`), Quelltextgroesse und Aufteilung in `.INC`-Dateien, die letzten Compilerzeilen sowie je Angleichungsschritt die Zahl und Adressen der aus dem Original uebernommenen Stellen. Zum Schluss stehen Vergleichsbytes und Laengen. Beispiel: `roundtrip_tinst_20261211/rt2.log`.

Zeilenenden: Alle erzeugten Quelltexte (`.pas`, `.INC` aus `split_inc.py` bzw. `rt2.py`) werden mit CRLF geschrieben (CP/M).

## 5. Große Quelltexte

Turbo Pascal 3 lädt nur etwa 24 KB Quelltext in den Editor. `split_inc.py` trennt auf oberster Ebene
(zwischen Deklarationen, nie mitten in einer Prozedur) und legt an:

* `NAME.PAS` – Programmkopf, `{$I NAME1.INC}` usw. und das Hauptprogramm,
* `NAME1.INC` … – Typen, Konstanten, Variablen und Prozeduren (Standard: höchstens 12000 Byte je Datei).

Dateinamen folgen dem 8.3-Schema von CP/M (die ersten fünf Zeichen des Namens plus laufende Nummer).

Beispiel:

```powershell
python tools/split_inc.py "tp samples/tinst.pas" "tp samples/tinst_inc" 9000
python tools/tpc_inc.py "tp samples/tinst_inc"
```

## 6. Unterstützte Programme und Grenzen

Byte-identischer Roundtrip: `SOLITAIR.COM`, `retc`, `setc`, `SUPDIR`, `zdir`, `totape`, `rafquick`, `dos-in`, `dos-out`, `tinst`, `GINST10`, `GINST11`, `GINSTC10`, `GINSTC11`, `TPTERM`, `readcass`, `QTITRIS`.

Alle Beispiele lassen sich dekompilieren und ergeben einen identischen Roundtrip.

Grundsätzliche Grenzen:

* Namen gehen verloren. Variablen heißen `var_1`, Parameter `par_1`, Prozeduren `proc_1`/`func_1`,
  Records `rec_1`, Felder `field_1`.
* Kommentare und Formatierung des Originals sind nicht rekonstruierbar.
* Die Typerkennung beruht auf Heuristiken. Mehrdeutiges (zum Beispiel `byte` oder `boolean` oder `char`)
  wird aus der Benutzung geschätzt.
* TP 2.00 und 2.01 haben dieselbe Signatur und sind nicht unterscheidbar; der Decompiler nimmt 2.00 an.
* Für TP 1.00 und 2.x wurde der Roundtrip noch nie ausgeführt; das Datenende ist dort eine Annahme
  (`Stack-Obergrenze + 0x80`).
* Der Quelltext ist für die Version des Originals gedacht und kann in anderen Versionen anders übersetzt
  werden.
