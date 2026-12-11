# Erstellt mit Claude Sonnet (Anthropic).
"""Erzeugt tpdecomp/rtl_tables.py aus den RTL-Listings aller TP-Versionen."""
import re, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = {'100': 'tp versionen/tp-rtl_100.lst', '200': 'tp versionen/tp-rtl_200.lst', '201': 'tp versionen/tp-rtl_201.lst',
         '300': 'tp versionen/tp-rtl_300.lst', '301': 'tp versionen/tp-rtl_301.lst'}
out = {}
for v, f in files.items():
    txt = open(os.path.join(root, f), encoding='latin1').read()
    i = txt.find('Symbol Table:')
    syms = {}
    for line in txt[i:].split('\n'):
        for m in re.finditer(r'\b([0-9A-F]{4})[#]?\s+(@?[A-Z][A-Z0-9_]*)', line):
            syms.setdefault(m.group(2), int(m.group(1), 16))
    pub = set()
    for m in re.finditer(r'PUBLIC\s+([A-Za-z0-9_,]+)', txt[:i]):
        for n in m.group(1).split(','):
            if n.strip(): pub.add(n.strip().upper())
    rtl = {syms[n]: n for n in pub if n in syms and syms[n] >= 0x100}
    # alle Labels (fuer Zusatzinfos): Name -> Adresse
    out[v] = {'rtl': dict(sorted(rtl.items())), 'sym': {k: a for k, a in syms.items() if a >= 0x100 or k in ('PROGSTART',)}}
    print(v, len(rtl), 'PascalProgram' , hex(syms.get('PASCALPROGRAM', 0)), 'HALT', hex(syms.get('HALTPROGRAM', 0)))
with open(os.path.join(root, 'tpdecomp', 'rtl_tables.py'), 'w') as fh:
    fh.write('"""Versionsabhaengige RTL-Symbole (erzeugt von tools/gen_rtl.py)."""\n')
    fh.write('RTL_BY_VERSION = {\n')
    for v in out: fh.write('  %r: %r,\n' % (v, out[v]['rtl']))
    fh.write('}\nSYM_BY_VERSION = {\n')
    for v in out: fh.write('  %r: %r,\n' % (v, out[v]['sym']))
    fh.write('}\n')
