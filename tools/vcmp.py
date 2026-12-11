# Erstellt mit Claude Sonnet (Anthropic).
"""vcmp.py: gleiches Programm in allen Versionen uebersetzen, Codes gegenueberstellen."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tpdecomp'))
from tpver import compile_v
from z80dis import fmt
from rtl_tables import RTL_BY_VERSION as R

def listing(src, v, opts={'end': '8FFF'}):
    com, out = compile_v(src.encode(), v, opts)
    if com is None or 'Error' in out:
        return None, out
    m = bytearray(65536); m[0x100:0x100 + len(com)] = com
    pc = int.from_bytes(m[0x101:0x103], 'little')
    names = R[v]
    # Ende = Code-Ende aus INITMEM-Argument
    end = None
    out_l = []
    start = pc
    # Kopf ueberspringen: bis nach CALL INITMEM
    while True:
        n, t, tg, k = fmt(m, pc, names)
        pc += n
        if k == 'call' and names.get(tg) == 'INITMEM': break
    res = []
    while pc < start + 0x2000:
        n, t, tg, k = fmt(m, pc, names)
        x = ''
        if k == 'call' and names.get(tg) in ('WRITECSTRING', 'LOADCSTRING'):
            l = m[pc + n]; x = ' DB %d' % l; n += 1 + l
        res.append('%04X %s%s' % (pc, t, x)); pc += n
        if 'HALTPROGRAM' in t: break
    return res, out

if __name__ == '__main__':
    src = open(sys.argv[1]).read()
    vs = sys.argv[2:] or ['100', '200', '201', '300', '301']
    ls = {v: listing(src, v) for v in vs}
    for v in vs:
        r, o = ls[v]
        print('=====', v); print('\n'.join(r) if r else o[-300:])
