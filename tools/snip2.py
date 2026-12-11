# Erstellt mit Claude Sonnet (Anthropic).
"""snip2.py DATEI [version]: Kopf (vor ---) + je Zeile hinter --- eine Anweisung; zeigt Code des Hauptprogramms."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tpdecomp'))
from tpver import compile_v
from z80dis import fmt
from rtl_tables import RTL_BY_VERSION as R
v = sys.argv[2] if len(sys.argv) > 2 else '300'
txt = open(sys.argv[1]).read()
HDR, body = txt.split('---', 1)
for s in [l for l in body.split('\n') if l.strip()]:
    src = HDR + 'begin\n' + s + '\nend.\n'
    com, out = compile_v(src.encode('latin1'), v, {'end': '8FFF'})
    if com is None or 'Error' in out:
        print('##', s, '\n   ', out.strip().split('\n')[-4:]); continue
    m = bytearray(65536); m[0x100:0x100 + len(com)] = com
    names = R[v]
    pc = int.from_bytes(m[0x101:0x103], 'little')
    while True:
        n, t, tg, k = fmt(m, pc, names); pc += n
        if k == 'call' and names.get(tg) == 'INITMEM': break
    if m[pc] == 0xC3 and int.from_bytes(m[pc+1:pc+3], 'little') > pc: pc = int.from_bytes(m[pc+1:pc+3], 'little')
    ops = []
    while len(ops) < 60:
        n, t, tg, k = fmt(m, pc, names)
        if k == 'call' and names.get(tg) in ('WRITECSTRING', 'LOADCSTRING'):
            l = m[pc + n]; t += ' DB %d,%r' % (l, bytes(m[pc + n + 1:pc + n + 1 + l]).decode('latin1')); n += 1 + l
        ops.append(t); pc += n
        if 'HALTPROGRAM' in t: break
    print('##', s); print('   ' + ' ; '.join(ops[:-1]))
