# Erstellt mit Claude Sonnet (Anthropic).
"""archiv.py [NAME.zip] : aktuellen Stand (Quellcode, Werkzeuge, Doku, Beispielausgaben) als ZIP sichern.

Ohne Namen: backup_JJJJMMTT_HHMM.zip im Projektverzeichnis.  __pycache__ und .pyc werden ausgelassen.
"""
import os, sys, time, zipfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else time.strftime('backup_%Y%m%d_%H%M.zip')

files = []
for top in ('tools', 'tpdecomp', 'doku'):
    for dp, dn, fn in os.walk(top):
        dn[:] = [d for d in dn if d != '__pycache__']
        files += [os.path.join(dp, f) for f in fn if not f.endswith('.pyc')]
files += [f for f in ('README.md', 'solitair_dekompiliert.pas') if os.path.exists(f)]
for f in ('tp samples/tinst.pas', 'tp samples/tinst.asm', 'tp samples/rafquick.pas', 'tp samples/rafquick.asm'):
    if os.path.exists(f): files.append(f)
for dp, dn, fn in os.walk('tp samples/tinst_inc'):
    files += [os.path.join(dp, f) for f in fn]

with zipfile.ZipFile(name, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(f, f.replace(os.sep, '/'))
with zipfile.ZipFile(name) as z:
    bad = z.testzip()
    print('%s: %d Dateien, %d Byte, Pruefung: %s' % (name, len(z.namelist()), os.path.getsize(name), 'OK' if bad is None else 'FEHLER ' + bad))
