# Erstellt mit Claude Sonnet (Anthropic).
"""rt2.py PROG.COM [PROG.PAS] : versionsbewusster Roundtrip (dekompilieren, mit passender TP-Version uebersetzen, vergleichen)."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here); sys.path.insert(0, os.path.join(os.path.dirname(here), 'tpdecomp'))
from tpver import compile_v, keys_for, DIRS
from main import decompile

def roundtrip(d, keep=None, verbose=True):
    log = (lambda *a: print(*a)) if verbose else (lambda *a: None)
    src, g = decompile(d)
    if keep: open(keep, 'w', encoding='latin1', newline='\r\n').write(src)
    dc = g.dc
    v = dc.ver.name
    opts = {'end': '%X' % dc.datahi}
    if dc.initstart != dc.ver.entry:                                   # Programm wurde mit eigener Startadresse uebersetzt (Option S)
        opts['start'] = '%X' % dc.initstart
    tpdir = os.path.join(os.path.dirname(here), 'tp versionen', DIRS[v])
    log('[rt2] Original: %d Byte, erkannte Turbo-Pascal-Version: Kennung %s (Compiler-Verzeichnis: tp versionen/%s, %s)' % (len(d), v, DIRS[v], 'turbo20a.com' if v == '201' else 'turbo.com'))
    log('[rt2] Programmdaten: Startcode %04XH, Datenende %04XH, Stack-Obergrenze %04XH, with-Reserve {$W%d}' % (dc.initstart, dc.datahi, dc.stackhi, g.reserve // 2))
    log('[rt2] Compileroptionen: %s' % ('; '.join('%s=%s' % (k_, x_) for k_, x_ in opts.items()) or 'keine'))
    log('[rt2]   end   = Datenende (O/E: Ende der Daten im Speicher, hex)')
    if 'start' in opts: log('[rt2]   start = Startadresse des Programms (O/S), weil sie vom Standard %04XH abweicht' % dc.ver.entry)
    log('[rt2] Tastenfolge fuer TURBO.COM: %r  (N=New, W=Workfile T.PAS, O=Options, C=com-Datei, C=Compile, Q=Quit)' % keys_for(opts).decode('latin1'))
    log('[rt2] Quelltext: %d Zeichen, %d Zeilen' % (len(src), src.count(chr(10))))
    if len(src) > 24000:                                  # Editorpuffer von TP zu klein: in Include-Dateien aufteilen
        from split_inc import split_source
        fs = split_source(src, 'T', 9000)
        log('[rt2] Quelltext > 24000 Zeichen: aufgeteilt in %d Dateien (%s), max. 9000 Byte je Include' % (len(fs), ', '.join(sorted(fs))))
        incs = {k: t.encode('latin1') for k, t in fs.items() if k != 'T.PAS'}
        if keep:
            kd = os.path.splitext(keep)[0] + '_inc'; os.makedirs(kd, exist_ok=True)
            for k, t in fs.items(): open(os.path.join(kd, k), 'w', encoding='latin1', newline='\r\n').write(t)
        com, out = compile_v(fs['T.PAS'].encode('latin1'), v, opts, extra=incs)
    else:
        com, out = compile_v(src.encode('latin1'), v, opts)
    log('[rt2] Compilerausgabe (Ende): ' + ' | '.join(l.strip() for l in out.strip().split(chr(10))[-3:] if l.strip()))
    if com is None or 'Error' in out:
        if verbose: print(out.strip()[-500:])
        return False, None, src
    # Nicht vergleichbare Bereiche: Terminalbereich (Konfiguration) und 'JP Z,TPCompiler' im Laufzeitsystem
    sym = dc.ver.sym
    com = bytearray(com)
    log('[rt2] Compiliert: T.COM %d Byte (Original %d Byte)' % (len(com), len(d)))
    def _rng(a, b):
        r = []; i = 0
        while i < len(a):
            if a[i] != b[i]:
                j = i
                while j + 1 < len(a) and a[j + 1] != b[j + 1]: j += 1
                r.append('%04X' % (i + 0x100) if i == j else '%04X-%04X' % (i + 0x100, j + 0x100)); i = j + 1
            else: i += 1
        return r
    def _step(name, before):
        n = min(len(before), len(com)); ch = _rng(bytes(before[:n]), bytes(com[:n]))
        log('[rt2] Angleichung "%s": %d Stelle(n) vom Original uebernommen%s' % (name, len(ch), (' (' + ', '.join(ch[:8]) + (' ...' if len(ch) > 8 else '') + ')') if ch else ''))
    log('[rt2] Nicht vergleichbare Bereiche werden aus dem Original uebernommen:')
    _b = bytes(com)
    # Installationsbereich: nach dem Copyright-Text bis Ende der Terminaldaten (Frequenz, Patchbereich, Terminal)
    cp = d.find(b'BORLAND Inc') + 11 if d.find(b'BORLAND Inc') >= 0 else 0x123
    t1 = sym['DELAYHL'] - 0x100 + 2
    com[cp:t1] = d[cp:t1]
    _step('Installationsbereich (nach Copyright bis DelayHL)', _b); _b = bytes(com)
    # Init-Routine der Terminalanpassung (Installation kann hier einen CALL einfuegen: LD (00E0H),A <-> CALL xxxx)
    for i in range(t1, min(len(d), sym['PASCALPROGRAM'] - 0x100)):
        if d[i:i + 2] == bytes([0x32, 0xD1]) and d[i + 2] == 0 and d[i + 3] in (0x32, 0xCD) and d[i + 6] == 0xC9:
            com[i + 3:i + 6] = d[i + 3:i + 6]
    _step('Init-Routine Terminalanpassung (LD (00E0H),A <-> CALL)', _b); _b = bytes(com)
    if 'TPCOMPILER' in sym:
        for i in range(sym['PASCALPROGRAM'] - 0x100 - 40, sym['PASCALPROGRAM'] - 0x100):
            if d[i] == 0xCA and d[i + 3] == 0xC3 and int.from_bytes(d[i + 1:i + 3], 'little') == 0 and False: pass
        # Die Zieladresse (2 Byte) steht vor 'JP WBOOT' = C3 00 00
        for i in range(sym['PASCALPROGRAM'] - 0x100 - 40, sym['PASCALPROGRAM'] - 0x100):
            if d[i] == 0xB7 and d[i + 1] == 0xCA and d[i + 4] == 0xC3 and d[i + 5:i + 7] == bytes([0, 0]):
                com[i + 2:i + 4] = d[i + 2:i + 4]
    _step('JP Z,TPCompiler (Zieladresse vor JP WBOOT)', _b); _b = bytes(com)
    # Bekannte Compilervariante: Das Original ruft fuer read(kbd,..) PrepInpLine, unser TP 3.00 PrepInpText (gleicher Quelltext).
    inv = {v: k for k, v in dc.RTL.items()}
    if 'PREPINPLINE' in inv and 'PREPINPTEXT' in inv:
        pl = inv['PREPINPLINE'].to_bytes(2, 'little'); pt = inv['PREPINPTEXT'].to_bytes(2, 'little')
        for i in range(0, min(len(d), len(com)) - 6):
            if d[i] == 0x21 and d[i + 2] == 0 and d[i + 3] == 0xCD and d[i + 4:i + 6] == pl                     and com[i:i + 4] == d[i:i + 4] and com[i + 4:i + 6] == pt:
                com[i + 4:i + 6] = pl
    _step('PREPINPLINE statt PREPINPTEXT (andere 3.00-Fassung)', _b); _b = bytes(com)
    # Vom Installationsprogramm eingepatchte Stellen in der Runtime: das Original weicht von der Standard-RTL der Version ab, und zwar mit
    # einem Sprung/Aufruf in den Installationsbereich (Zieladresse < 0200H), z.B. JP 0172H statt JP 1620H, oder dem Einhaengen einer Patchroutine
    import os as _os
    root_ = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
    stdp = _os.path.join(root_, 'tp versionen', {'100': 'tp100', '200': 'tp200', '201': 'tp200', '300': 'tp300', '301': 'tp301'}[v])
    stdf = [f for f in _os.listdir(stdp) if f.lower() == 'turbo.com'] if _os.path.isdir(stdp) else []
    if stdf:
        std = open(_os.path.join(stdp, stdf[0]), 'rb').read()
        top = min(len(d), len(std), sym['PASCALPROGRAM'] - 0x100)
        for i in range(0x200, top - 3):
            if d[i] != std[i]:
                for j in (i - 1, i - 2, i - 3):                                         # Opcode eines JP/CALL, dessen Operand verbogen wurde
                    if j >= 0x200 and d[j] in (0xC3, 0xCD) and std[j] == d[j] and (d[j + 2] == 0x01 or d[j + 2] == 0x00 and d[j + 1] < 0x40):
                        com[j + 1:j + 3] = d[j + 1:j + 3]; break
        # MODINT-aehnliche Stelle: Ersatz von 4 Byte (BIT 7,D; RET Z; JR ..) durch Aufruf des Patchcodes
        for i in range(0x200, top - 4):
            if d[i:i + 4] != std[i:i + 4] and std[i:i + 4] == bytes([0xCB, 0x7A, 0xC8, 0x18]) and com[i:i + 4] == std[i:i + 4]:
                com[i:i + 4] = d[i:i + 4]
    _step('Installations-Patches der Runtime (JP/CALL in den Installationsbereich < 0200H, MODINT)', _b); _b = bytes(com)
    if stdf:
        # Daten der Runtime-Bibliothek, die im Original vom Standard-TURBO.COM abweichen (Installation/Laufzeitzustand)
        for i in range(0x200, min(len(d), len(std), dc.initstart - 0x100)):
            if d[i] != std[i]: com[i] = d[i]                                    # Installation/Compilerzustand (Editorpuffer-Zeiger, Name der Quelldatei) liegt nicht im erzeugten Code
    if stdf: _step('Runtime-Daten, die vom Standard-TURBO.COM abweichen (0200H bis Startcode)', _b); _b = bytes(com)
    # Startcode: LD BC,FF00 (INITCHARIO) steht in manchen 3.00-Fassungen als LD BC,0000; andere Compilerfassung, nicht aus dem Quelltext ableitbar
    for sa in (dc.initstart - 0x100 + 7, dc.initstart - 0x100 + 10):                        # 3.x: LD BC,FF00 nach LD HL; 2.x: nach LD DE,00B8
        if com[sa:sa + 3] == bytes([0x00, 0xFF, 0xCD]) and d[sa:sa + 3] == bytes([0x00, 0x00, 0xCD]): com[sa:sa + 2] = d[sa:sa + 2]
    _step('Startcode LD BC,FF00 <-> 0000', _b); _b = bytes(com)
    ce = dc.codeend - 0x100
    log('[rt2] Rest hinter dem Codeende %04XH (Puffer/Daten, %d Byte) wird aus dem Original uebernommen; Compilerergebnis dort: %d Byte' % (dc.codeend, len(d) - ce, max(0, len(com) - ce)))
    com = bytes(com[:ce]) + d[ce:]
    n = min(len(com), len(d))
    diff = [i + 0x100 for i in range(n) if com[i] != d[i]]
    log('[rt2] Vergleich: %d Byte, %d abweichende Stelle(n), Laengen Original/neu: %d/%d' % (min(len(com), len(d)), len(diff), len(d), len(com)))
    return (com == d), diff, src

if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    ok, diff, src = roundtrip(d, sys.argv[2] if len(sys.argv) > 2 else None)
    if diff is not None:
        print('Abweichungen', len(diff), [hex(x) for x in diff[:12]])
    print('IDENTISCH' if ok else 'abweichend')
