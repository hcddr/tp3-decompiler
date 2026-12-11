# Erstellt mit Claude Sonnet (Anthropic).
"""tpc_inc.py [VERZEICHNIS | -s QUELLTEXT] : mit TURBOCOM.COM (TP 3.00) im Emulator uebersetzen, Fehlertext im Klartext.

  python tools/tpc_inc.py "tp samples/tinst_inc"      # Verzeichnis mit HAUPT.PAS (= Datei mit {$I}) und *.INC
  python tools/tpc_inc.py -s "program t; begin end."  # einzelner Quelltext
Im Verzeichnis wird die erste *.PAS-Datei als Hauptdatei (PROG.PAS) verwendet.
"""
import sys, os, shutil, tempfile
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from z80cpm import CPM
ROOT = os.path.dirname(here)


def compile_files(files):
    """files: {name: bytes}; Hauptdatei PROG.PAS.  Rueckgabe (Ausgabetext, COM-Bytes|None)."""
    work = tempfile.mkdtemp(prefix='tpc_')
    for f in ('TURBOCOM.COM', 'TURBO.MSG'): shutil.copy(os.path.join(ROOT, f), work)
    for n, b in files.items():
        open(os.path.join(work, n), 'wb').write(b.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n') + b'\x1a')
    c = CPM(work, b'')
    c.load_com(os.path.join(work, 'TURBOCOM.COM'), b' PROG')
    c.run()
    out = bytes(c.out).replace(b'\r', b'').decode('latin1')
    p = os.path.join(work, 'PROG.COM')
    com = open(p, 'rb').read() if os.path.exists(p) else None
    shutil.rmtree(work, ignore_errors=True)
    return out[out.find('Compiling'):], com


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '-s':
        files = {'PROG.PAS': sys.argv[2].replace('\\n', '\n').encode('latin1')}
    else:
        d = sys.argv[1]
        files = {}
        main = next(f for f in sorted(os.listdir(d)) if f.upper().endswith('.PAS'))
        for f in os.listdir(d):
            files['PROG.PAS' if f == main else f] = open(os.path.join(d, f), 'rb').read()
    out, com = compile_files(files)
    print(out[-420:])
