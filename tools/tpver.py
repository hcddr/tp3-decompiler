# Erstellt mit Claude Sonnet (Anthropic).
"""Versionsunabhaengiger Compileraufruf: compile(src, version) -> (com|None, konsole)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tpi import run_turbo
import re

DIRS = {'100': 'tp100', '200': 'tp200', '201': 'tp200', '300': 'tp300', '301': 'tp301'}

CRLF = bytes([13, 10]); LF = bytes([10]); EOF = bytes([26])


def keys_for(opts=None):
    """Tastenfolge fuer den interaktiven TURBO.COM: N(ew) W(ork file) T.PAS, [O(ptions) S/E (Start-/Endadresse) Q], O(ptions) C(om file) Q, C(ompile) Q(uit)."""
    keys = b'NWT' + bytes([13])
    if opts and (opts.get('start') or opts.get('end')):
        keys += b'O'
        if opts.get('start'): keys += b'S' + opts['start'].encode() + bytes([13])
        if opts.get('end'): keys += b'E' + opts['end'].encode() + bytes([13])
        keys += b'Q'
    keys += b'OC' + b'Q' + b'C' + b'Q'
    return keys


def compile_v(src, version='300', opts=None, extra=None):
    """opts: dict(start=hex|None, end=hex|None). Gibt (com, konsole)."""
    src = src.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n') + b'\x1a'
    keys = keys_for(opts)
    files = {'T.PAS': src}
    for k, v in (extra or {}).items():
        files[k] = v.replace(CRLF, LF).replace(LF, CRLF) + EOF
    c, work, r = run_turbo(DIRS[version], keys, files, maxsteps=60_000_000, exe=('turbo20a.com' if version == '201' else None))
    out = bytes(c.out).replace(b'\r', b'').decode('latin1')
    p = os.path.join(work, 'T.COM')
    com = open(p, 'rb').read() if os.path.exists(p) else None
    import shutil; shutil.rmtree(work, ignore_errors=True)
    return com, out

if __name__ == '__main__':
    v = sys.argv[1]
    com, out = compile_v(b'program t;\nvar i:integer;\nbegin\n i:=1;\nend.\n', v)
    print(out[-400:]); print(len(com) if com else None)
