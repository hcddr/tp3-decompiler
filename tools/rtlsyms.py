# Erstellt mit Claude Sonnet (Anthropic).
import re,sys
def load(lst='tp-rtl.lst'):
    syms={}
    txt=open(lst,encoding='latin1').read()
    i=txt.find('Symbol Table:')
    for m in re.finditer(r'([0-9A-F]{4})[#]?\s+(@?[A-Z0-9_]+)',txt[i:]):
        syms.setdefault(int(m.group(1),16),[]).append(m.group(2))
    return syms
