# Erstellt mit Claude Sonnet (Anthropic).
"""split_inc.py PROG.PAS [ZIELVERZ] [MAXBYTES] : Pascal-Quelltext in Include-Dateien ({$I NAME.INC}) aufteilen.

Getrennt wird nur auf oberster Ebene (zwischen Prozedur-/Funktions-/Variablendeklarationen, nie mitten in einer Prozedur).
Hauptdatei  NAME.PAS : Programmkopf, Typen, Konstanten, Variablen sowie alle {$I}-Zeilen und der Hauptprogrammrumpf
Include     NAMEn.INC: Folge von Deklarationen (je hoechstens MAXBYTES Byte, Standard 12000)
Dateinamen 8.3 (CP/M): Praefix = erste 5 Zeichen des Namens + laufende Nummer.
Aufruf aus Python:  split_source(text, name, maxbytes) -> {dateiname: text}
"""
import os, re, sys

TOK = re.compile(r"'(?:[^']|'')*'|\{[^}]*\}|\(\*.*?\*\)|[A-Za-z_][A-Za-z_0-9]*", re.S)


def scan(lines):
    """Pro Zeile: Zustand (Tiefe) am Zeilenanfang.  Rueckgabe: Liste bool 'oberste Ebene' je Zeile und Index der Hauptprogramm-begin-Zeile."""
    bd = 0
    stack = []                       # [bd_beim_Kopf, Rumpf_begonnen]
    top = []
    main_begin = None
    for i, ln in enumerate(lines):
        top.append(bd == 0 and not stack)
        for m in TOK.finditer(ln):
            t = m.group(0)
            if t[0] in "'{(": continue
            w = t.lower()
            if w in ('procedure', 'function'):
                stack.append([bd, False])
            elif w in ('begin', 'case', 'record'):
                if w == 'begin' and stack and not stack[-1][1] and stack[-1][0] == bd: stack[-1][1] = True
                elif w == 'begin' and not stack and bd == 0: main_begin = i if main_begin is None else main_begin
                bd += 1
            elif w == 'end':
                bd -= 1
                if stack and stack[-1][1] and stack[-1][0] == bd: stack.pop()
            elif w == 'forward' and stack and not stack[-1][1]:
                stack.pop()
    return top, main_begin


def split_source(text, name='PROG', maxbytes=12000):
    lines = text.split('\n')
    if lines and lines[-1] == '': lines.pop()
    top, main_begin = scan(lines)
    if main_begin is None: raise ValueError('Hauptprogramm (begin) nicht gefunden')
    # Kopf: bis zur ersten Prozedur/Funktion auf oberster Ebene
    first = next(i for i, ln in enumerate(lines) if top[i] and re.match(r'(\{\$A[+-]\}|procedure|function)\b', ln, re.I))
    # Kopf: 'program'-Zeile und Schalter bleiben in der Hauptdatei, type/const/var-Abschnitte gehen in Include-Dateien
    hstart = next((i for i in range(first) if re.match(r'(type|const|var|label)', lines[i], re.I)), first)
    head = lines[:hstart]
    hdecl = []                                   # (Zeilen) mit wiederholtem Abschnittswort bei Trennung mitten im Abschnitt
    sect = None
    for i in range(hstart, first):
        mm = re.match(r'(type|const|var|label)', lines[i], re.I)
        if mm: sect = mm.group(1); hdecl.append((i, lines[i], sect, True)); continue
        hdecl.append((i, lines[i], sect, False))
    # Deklarationsbereich [first, main_begin) in Stuecke (an Zeilen oberster Ebene, die eine Deklaration beginnen)
    starts = [i for i in range(first, main_begin) if top[i] and re.match(r'(\{\$A[+-]\}|procedure\b|function\b|var\b|label\b|const\b|type\b)', lines[i], re.I)]
    # {$A+} gehoert zur folgenden Prozedur: Folgezeile ohne eigenen Beginn zusammenfassen
    pieces = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else main_begin
        if re.match(r'\{\$A[+-]\}', lines[s], re.I) and pieces == [] or (pieces and re.match(r'\{\$A[+-]\}', lines[pieces[-1][0]], re.I) and pieces[-1][1] == s and re.match(r'(procedure|function)\b', lines[s], re.I)):
            if pieces and pieces[-1][1] == s: pieces[-1] = (pieces[-1][0], e); continue
        pieces.append((s, e))
    if pieces and pieces[0][0] != first: pieces.insert(0, (first, pieces[0][0]))
    files = {}
    base = re.sub(r'[^A-Za-z0-9]', '', name)[:5].upper() or 'PROG'
    cur = []; size = 0; n = 0; incs = []
    wcur = [None]
    for ln_ in head:
        mw = re.match(r'[{][$]W(\d+)[}]', ln_)
        if mw: wcur[0] = mw.group(1)
    def flush():
        nonlocal cur, size, n
        if not cur: return
        n += 1; fn = '%s%d.INC' % (base, n)
        pre = ['{$W%s}' % wcur[0]] if wcur[0] is not None and not (cur and re.match(r'[{][$]W\d+[}]', cur[0])) else []   # {$W} gilt nicht ueber Dateigrenzen
        files[fn] = '\n'.join(pre + cur) + '\n'; incs.append(fn)
        for ln_ in cur:
            mw = re.match(r'[{][$]W(\d+)[}]', ln_)
            if mw: wcur[0] = mw.group(1)
        cur = []; size = 0
    started = {'v': None}
    def head_blocks():
        cur2 = []; sz2 = 0; last = None; res = []
        for (i, ln, sec, is_hdr) in hdecl:
            if cur2 and top[i] and sz2 + len(ln) + 1 > maxbytes and not is_hdr:
                res.append(cur2); cur2 = [sec] if sec else []; sz2 = 0
            cur2.append(ln); sz2 += len(ln) + 1
        if cur2: res.append(cur2)
        return res
    for hb in head_blocks():
        if hb and hb[0] in ('type', 'const', 'var', 'label') and len(hb) > 1 and not re.match(r'(type|const|var|label)', hb[1], re.I) is None: hb = hb[1:] if hb[0] == hb[1] else hb
        sz = sum(len(x) + 1 for x in hb)
        if cur and size + sz > maxbytes: flush()
        cur += hb; size += sz
        flush()
    for s, e in pieces:
        blk = lines[s:e]
        sz = sum(len(x) + 1 for x in blk)
        if cur and size + sz > maxbytes: flush()
        cur += blk; size += sz
    flush()
    main = head + ['{$I %s}' % f for f in incs] + lines[main_begin:]
    files['%s.PAS' % base] = '\n'.join(main) + '\n'
    return files


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    src = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + '_inc'
    mx = int(sys.argv[3]) if len(sys.argv) > 3 else 12000
    text = open(src, encoding='latin1').read()
    fs = split_source(text, os.path.splitext(os.path.basename(src))[0], mx)
    os.makedirs(outdir, exist_ok=True)
    for fn, t in fs.items():
        open(os.path.join(outdir, fn), 'w', encoding='latin1', newline='\r\n').write(t)
        print('%-12s %6d Byte  %5d Zeilen' % (fn, len(t), t.count('\n')))
