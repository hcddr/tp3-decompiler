# Erstellt mit Claude Sonnet (Anthropic).
"""batch.py : alle Beispielprogramme dekompilieren + Roundtrip, Kurzbericht."""
import sys, os, glob, traceback
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here); sys.path.insert(0, os.path.join(os.path.dirname(here), 'tpdecomp'))
from rt2 import roundtrip
root = os.path.dirname(here)
files = sys.argv[1:] or sorted(glob.glob(os.path.join(root, 'tp samples', '*.[cC][oO][mM]')))
os.makedirs(os.path.join(root, 'out'), exist_ok=True)
for f in files:
    f = os.path.join(root, f) if not os.path.isabs(f) and not os.path.exists(f) else f
    name = os.path.basename(f)
    d = open(f, 'rb').read()
    try:
        ok, diff, src = roundtrip(d, os.path.join(root, 'out', name.rsplit('.', 1)[0].lower() + '.pas'), verbose=False)
        print('%-14s %s  %s' % (name, 'IDENTISCH' if ok else 'abweichend', '' if diff is None else '%d Bytes, erste %s' % (len(diff), [hex(x) for x in diff[:6]])))
    except Exception as e:
        tb = traceback.extract_tb(e.__traceback__)[-1]
        print('%-14s FEHLER %s: %s  (%s:%d)' % (name, type(e).__name__, str(e)[:90], os.path.basename(tb.filename), tb.lineno))
