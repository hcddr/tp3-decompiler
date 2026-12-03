"""rt2.py PROG.COM [PROG.PAS] : versionsbewusster Roundtrip (dekompilieren, mit passender TP-Version uebersetzen, vergleichen)."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here); sys.path.insert(0, os.path.join(os.path.dirname(here), 'tpdecomp'))
from tpver import compile_v
from main import decompile

def roundtrip(d, keep=None, verbose=True):
    src, g = decompile(d)
    if keep: open(keep, 'w', encoding='latin1').write(src)
    dc = g.dc
    v = dc.ver.name
    opts = {'end': '%X' % dc.datahi}
    if len(src) > 24000:                                  # Editorpuffer von TP zu klein: in Include-Dateien aufteilen
        from split_inc import split_source
        fs = split_source(src, 'T', 9000)
        incs = {k: t.encode('latin1') for k, t in fs.items() if k != 'T.PAS'}
        if keep:
            kd = os.path.splitext(keep)[0] + '_inc'; os.makedirs(kd, exist_ok=True)
            for k, t in fs.items(): open(os.path.join(kd, k), 'w', encoding='latin1', newline=chr(10)).write(t)
        com, out = compile_v(fs['T.PAS'].encode('latin1'), v, opts, extra=incs)
    else:
        com, out = compile_v(src.encode('latin1'), v, opts)
    if com is None or 'Error' in out:
        if verbose: print(out.strip()[-500:])
        return False, None, src
    # Nicht vergleichbare Bereiche: Terminalbereich (Konfiguration) und 'JP Z,TPCompiler' im Laufzeitsystem
    sym = dc.ver.sym
    com = bytearray(com)
    # Installationsbereich: nach dem Copyright-Text bis Ende der Terminaldaten (Frequenz, Patchbereich, Terminal)
    cp = d.find(b'BORLAND Inc') + 11 if d.find(b'BORLAND Inc') >= 0 else 0x123
    t1 = sym['DELAYHL'] - 0x100 + 2
    com[cp:t1] = d[cp:t1]
    # Init-Routine der Terminalanpassung (Installation kann hier einen CALL einfuegen: LD (00E0H),A <-> CALL xxxx)
    for i in range(t1, min(len(d), sym['PASCALPROGRAM'] - 0x100)):
        if d[i:i + 2] == bytes([0x32, 0xD1]) and d[i + 2] == 0 and d[i + 3] in (0x32, 0xCD) and d[i + 6] == 0xC9:
            com[i + 3:i + 6] = d[i + 3:i + 6]
    if 'TPCOMPILER' in sym:
        for i in range(sym['PASCALPROGRAM'] - 0x100 - 40, sym['PASCALPROGRAM'] - 0x100):
            if d[i] == 0xCA and d[i + 3] == 0xC3 and int.from_bytes(d[i + 1:i + 3], 'little') == 0 and False: pass
        # Die Zieladresse (2 Byte) steht vor 'JP WBOOT' = C3 00 00
        for i in range(sym['PASCALPROGRAM'] - 0x100 - 40, sym['PASCALPROGRAM'] - 0x100):
            if d[i] == 0xB7 and d[i + 1] == 0xCA and d[i + 4] == 0xC3 and d[i + 5:i + 7] == bytes([0, 0]):
                com[i + 2:i + 4] = d[i + 2:i + 4]
    # Bekannte Compilervariante: Das Original ruft fuer read(kbd,..) PrepInpLine, unser TP 3.00 PrepInpText (gleicher Quelltext).
    inv = {v: k for k, v in dc.RTL.items()}
    if 'PREPINPLINE' in inv and 'PREPINPTEXT' in inv:
        pl = inv['PREPINPLINE'].to_bytes(2, 'little'); pt = inv['PREPINPTEXT'].to_bytes(2, 'little')
        for i in range(0, min(len(d), len(com)) - 6):
            if d[i] == 0x21 and d[i + 2] == 0 and d[i + 3] == 0xCD and d[i + 4:i + 6] == pl                     and com[i:i + 4] == d[i:i + 4] and com[i + 4:i + 6] == pt:
                com[i + 4:i + 6] = pl
    ce = dc.codeend - 0x100
    com = bytes(com[:ce]) + d[ce:]
    n = min(len(com), len(d))
    diff = [i + 0x100 for i in range(n) if com[i] != d[i]]
    return (com == d), diff, src

if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    ok, diff, src = roundtrip(d, sys.argv[2] if len(sys.argv) > 2 else None)
    if diff is not None:
        print('Abweichungen', len(diff), [hex(x) for x in diff[:12]])
    print('IDENTISCH' if ok else 'abweichend')
