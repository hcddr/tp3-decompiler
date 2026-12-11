# Erstellt mit Claude Sonnet (Anthropic).
"""rawdiff.py PROG.COM : Roundtrip OHNE die Toleranzen von rt2.py; zeigt alle Rohabweichungen (Adresse, Original, neu) mit RTL-Namen."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here); sys.path.insert(0, os.path.join(os.path.dirname(here), 'tpdecomp'))
from tpver import compile_v
from main import decompile

d = open(sys.argv[1], 'rb').read()
src, g = decompile(d)
dc = g.dc
opts = {'end': '%X' % dc.datahi}
if dc.initstart != dc.ver.entry: opts['start'] = '%X' % dc.initstart
if len(src) > 24000:
    from split_inc import split_source
    fs = split_source(src, 'T', 9000)
    com, out = compile_v(fs['T.PAS'].encode('latin1'), dc.ver.name, opts, extra={k: t.encode('latin1') for k, t in fs.items() if k != 'T.PAS'})
else:
    com, out = compile_v(src.encode('latin1'), dc.ver.name, opts)
if com is None: print(out[-300:]); sys.exit(1)
ce = dc.codeend - 0x100
inv = {v: k for k, v in dc.RTL.items()}
diffs = [i for i in range(min(len(d), len(com), ce)) if d[i] != com[i]]
if len(sys.argv) > 3: open(sys.argv[3], 'wb').write(bytes(com))
print('Rohabweichungen bis Codeende:', len(diffs))
last = -9
for i in diffs[:int(sys.argv[2]) if len(sys.argv) > 2 else 60]:
    if i - last > 2:
        o = int.from_bytes(d[i-1:i+1], 'little') if False else None
        print('%04X  orig %s  neu %s' % (i + 0x100, d[i-1:i+3].hex(), com[i-1:i+3].hex()))
    last = i
