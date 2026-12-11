# Erstellt mit Claude Sonnet (Anthropic).
"""parse_only.py : nur dekompilieren (ohne Roundtrip), Fehler je Beispielprogramm zeigen."""
import sys, os, glob, traceback
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here); sys.path.insert(0, os.path.join(os.path.dirname(here), 'tpdecomp'))
from main import decompile
root = os.path.dirname(here)
files = sys.argv[1:] or sorted(glob.glob(os.path.join(root, 'tp samples', '*.[cC][oO][mM]')))
os.makedirs(os.path.join(root, 'out'), exist_ok=True)
for f in files:
    d = open(f, 'rb').read(); name = os.path.basename(f)
    try:
        src, g = decompile(d)
        open(os.path.join(root, 'out', name.rsplit('.', 1)[0].lower() + '.pas'), 'w', encoding='latin1').write(src)
        print('%-14s OK  %d Zeilen' % (name, src.count('\n')))
    except Exception as e:
        tb = traceback.extract_tb(e.__traceback__)[-1]
        print('%-14s %s: %s (%s:%d)' % (name, type(e).__name__, str(e)[:100], os.path.basename(tb.filename), tb.lineno))
