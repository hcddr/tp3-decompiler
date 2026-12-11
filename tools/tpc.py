# Erstellt mit Claude Sonnet (Anthropic).
"""Ruft TURBOCOM.COM (Turbo Pascal 3.0, Kommandozeilen-Compiler) im Emulator auf.

    python tpc.py quelle.pas      ->  quelle.com
"""
import sys, os, shutil, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from z80cpm import CPM
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def compile_pas(src, work=None, opts=b''):
    """Uebersetzt Pascal-Quelltext (bytes). Gibt (com_bytes|None, konsole, status) zurueck."""
    work = work or tempfile.mkdtemp(prefix='tpc_')
    for f in ('TURBOCOM.COM', 'TURBO.MSG'):
        shutil.copy(os.path.join(ROOT, f), work)
    src = src.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n') + b'\x1a'
    with open(os.path.join(work, 'PROG.PAS'), 'wb') as fh:
        fh.write(src)
    c = CPM(work, b'')
    c.load_com(os.path.join(work, 'TURBOCOM.COM'), b' PROG' + opts)
    r = c.run()
    out = bytes(c.out).replace(b'\r', b'')
    p = os.path.join(work, 'PROG.COM')
    com = open(p, 'rb').read() if os.path.exists(p) else None
    shutil.rmtree(work, ignore_errors=True)
    return com, out.decode('latin1'), r


if __name__ == '__main__':
    src = open(sys.argv[1], 'rb').read()
    com, out, r = compile_pas(src)
    print(out, r)
    if com:
        open(os.path.splitext(sys.argv[1])[0] + '.com', 'wb').write(com)
        print(len(com))
