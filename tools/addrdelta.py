# Erstellt mit Claude Sonnet (Anthropic).
"""addrdelta.py PROG.COM : Adressabweichungen der Datenadressen zwischen Original und Uebersetzung (bis zur ersten Befehlsabweichung)."""
import sys, re, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here); sys.path.insert(0, os.path.join(os.path.dirname(here), 'tpdecomp'))
from tpver import compile_v
from main import decompile
from z80dis import dis
from split_inc import split_source
d = open(sys.argv[1], 'rb').read()
src, g = decompile(d)
fs = split_source(src, 'T', 9000)
com, out = compile_v(fs['T.PAS'].encode('latin1'), g.dc.ver.name, {'end': '%X' % g.dc.datahi}, extra={k: v.encode('latin1') for k, v in fs.items() if k != 'T.PAS'})
m1 = bytearray(65536); m1[0x100:0x100 + len(d)] = d
m2 = bytearray(65536); m2[0x100:0x100 + len(com)] = com
a = g.dc.initstart; pairs = {}
while a < g.dc.codeend:
    n1, t1, _, _ = dis(m1, a); n2, t2, _, _ = dis(m2, a)
    r1 = re.findall(r'[0-9A-F]{4}H', t1); r2 = re.findall(r'[0-9A-F]{4}H', t2)
    if n1 == n2 and len(r1) == len(r2):
        for x, y in zip(r1, r2):
            xi = int(x[:4], 16); yi = int(y[:4], 16)
            if xi >= 0x8000 and xi != 0xFFFF: pairs[xi] = yi
    a += n1
prev = None
for x in sorted(pairs, reverse=True):
    dl = x - pairs[x]
    if dl != prev:
        v = g.vars.get(x); print('%04X->%04X delta %d' % (x, pairs[x], dl), v and (v.name, v.owner and v.owner.name, v.size)); prev = dl
