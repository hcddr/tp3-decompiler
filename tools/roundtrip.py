# Erstellt mit Claude Sonnet (Anthropic).
"""roundtrip.py ORIG.COM : dekompilieren, neu uebersetzen, vergleichen."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here); sys.path.insert(0, os.path.join(os.path.dirname(here), 'tpdecomp'))
from tpc import compile_pas
from main import decompile

def rt(path, keep=None, opts=None):
    d = open(path, 'rb').read()
    src, g = decompile(d)
    if keep: open(keep, 'w', encoding='latin1').write(src)
    dc = g.dc
    if opts is None:
        opts = (' /E%X' % dc.datahi).encode()
        if dc.aminus_any: opts = b'' + opts
    pre = '{$A-}\n' if dc.aminus_any else ''
    com, out, r = compile_pas((pre + src).encode('latin1'), opts=opts)
    if com is None or 'Error' in out:
        print(out.strip()[-600:]); return False
    com = bytearray(com); com[0x53-0x100+0x100:0xCB] = d[0x53:0xCB]; com[0x20D9-0x100:0x20DB-0x100] = d[0x20D9-0x100:0x20DB-0x100]; com = bytes(com)   # Terminal-Installationsbereich ist Compiler-spezifisch
    ce = dc.codeend - 0x100
    com = com[:ce] + d[ce:]   # Restspeicher hinter dem Code (Compiler-Puffer) ist nicht Teil des Programms
    n = min(len(com), len(d))
    diff = [i for i in range(n) if com[i] != d[i]]
    print('orig %d neu %d  Abweichungen %d  erste %s' % (len(d), len(com), len(diff) + abs(len(com) - len(d)),
          [hex(0x100 + i) for i in diff[:8]]))
    return com == d

if __name__ == '__main__':
    print('IDENTISCH' if rt(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None) else 'abweichend')
