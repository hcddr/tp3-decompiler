# Erstellt mit Claude Sonnet (Anthropic).
"""Interaktiven TURBO.COM (beliebige Version) im Emulator mit Tastenfolge steuern."""
import sys, os, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z80cpm import CPM
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run_turbo(version_dir, keys, files, maxsteps=300_000_000, exe=None):
    work = tempfile.mkdtemp(prefix='tpi_')
    d = os.path.join(ROOT, 'tp versionen', version_dir)
    for f in os.listdir(d):
        shutil.copy(os.path.join(d, f), os.path.join(work, f))
    for n, b in files.items():
        open(os.path.join(work, n), 'wb').write(b)
    c = CPM(work, keys)
    c.quiet_status = True
    exe = exe or [f for f in os.listdir(d) if f.lower() == 'turbo.com'][0]
    c.load_com(os.path.join(work, exe), b'')
    r = c.run(maxsteps)
    return c, work, r

if __name__ == '__main__':
    vd = sys.argv[1]
    keys = sys.argv[2].encode('latin1').decode('unicode_escape').encode('latin1')
    c, work, r = run_turbo(vd, keys, {})
    sys.stdout.buffer.write(bytes(c.out)); print('\n---', r, os.listdir(work))
