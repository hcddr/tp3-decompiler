# Erstellt mit Claude Sonnet (Anthropic).
"""first_diff.py PROG.COM : dekompilieren, uebersetzen und die erste inhaltlich abweichende Anweisung zeigen (Adressen normiert)."""
import sys, re, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here); sys.path.insert(0, os.path.join(os.path.dirname(here), 'tpdecomp'))
from tpver import compile_v
from main import decompile
from z80dis import dis
d = open(sys.argv[1], 'rb').read()
src, g = decompile(d)
extra = None
if len(sys.argv) > 3: src = open(sys.argv[3], encoding='latin1').read()
if len(src) > 24000:
    from split_inc import split_source
    fs = split_source(src, 'T', 9000)
    src = fs['T.PAS']; extra = {k: v.encode('latin1') for k, v in fs.items() if k != 'T.PAS'}
opts = {'end': '%X' % g.dc.datahi}
if g.dc.initstart != g.dc.ver.entry: opts['start'] = '%X' % g.dc.initstart
com, out = compile_v(src.encode('latin1'), g.dc.ver.name, opts, extra=extra)
if com is None: print('Uebersetzung fehlgeschlagen'); sys.exit(1)
m1 = bytearray(65536); m1[0x100:0x100 + len(d)] = d
m2 = bytearray(65536); m2[0x100:0x100 + len(com)] = com
norm = lambda t: re.sub(r'[0-9A-F]{4}H', 'ADR', t)
a = g.dc.initstart
ctx = int(sys.argv[2]) if len(sys.argv) > 2 else 8
while a < g.dc.codeend:
    n1, t1, _, _ = dis(m1, a); n2, t2, _, _ = dis(m2, a)
    if n1 != n2 or norm(t1) != norm(t2):
        print('erste Abweichung bei %04X' % a)
        x = y = a
        for i in range(ctx):
            n1, t1, _, _ = dis(m1, x); n2, t2, _, _ = dis(m2, y)
            print('  orig %04X %-24s neu %04X %s' % (x, t1, y, t2)); x += n1; y += n2
        break
    a += n1
else:
    print('Befehlsfolge identisch (Adressen koennen abweichen)')
