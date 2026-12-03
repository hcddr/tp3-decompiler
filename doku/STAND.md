# Stand der Arbeit (2026-12-01)

## Ergebnisse

| Programm | Dekompilierung | Roundtrip |
|---|---|---|
| `SOLITAIR.COM` | ja | byte-identisch (mit Toleranz `PREPINPLINE`) |
| `tp samples/retc.com`, `setc.com` | ja | byte-identisch |
| `tp samples/SUPDIR.COM` | ja | byte-identisch |
| `tp samples/zdir.com` | ja | byte-identisch |
| `tp samples/totape.com` | ja | byte-identisch |
| `tp samples/tinst.com` | ja | Quelltext übersetzt fehlerfrei (Code 16403 Byte), aber **nicht identisch** (Original 16032 Byte) |
| `tp samples/TPTERM.COM`, `readcass.com` | ja | nicht geprüft / offen |
| `tp samples/rafquick.com` | ja | byte-identisch |
| `dos-in.com`, `dos-out.com` | nein (`stack leer`) | – |

Die sieben byte-identischen Programme wurden zuletzt am 2026-12-01 nach allen Änderungen geprüft.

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

## Offene Punkte

1. **`tinst.com` nicht identisch.** Die Abweichung beginnt am Programmanfang:
   * Im Original steht zuerst die Konstante `'COM'` (`03 43 4F 4D`), dann Code (`MEMAVAIL`, `MAXAVAIL`, ...).
     In der Übersetzung folgt auf `'COM'` ein anderes Muster: `C9 06 'TURBO.'` samt Füllbytes. Vermutete
     Ursache (nicht bewiesen): Die typisierte Konstante `'TURBO.'` liegt im Original bei `5782H` zwischen zwei
     Prozeduren, der Quelltext deklariert sie aber im globalen Konstantenblock.
   * Dadurch weichen Startcode, Codeende und alle Datenadressen ab.
   * Nächster Schritt: Konstanten, die zwischen Prozeduren liegen (`topconst`), im Quelltext an der richtigen
     Stelle deklarieren (als typisierte Konstanten der Prozedur, die sie benutzt, vgl. `littop`), nicht im
     globalen Konstantenblock.
2. `TPTERM.COM`: Blockzuweisung String/Array (Fehler 62), Typangleichung unvollständig.
3. `readcass`: `CALL F3F8H` mit Carry-Rückgabe sollte als zusammenhängender Inline-Block erscheinen.
4. `dos-in`, `dos-out` (leerer Stack, `READLINE`) lassen sich nicht dekompilieren.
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
