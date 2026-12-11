# Erstellt mit Claude Sonnet (Anthropic).
"""lab.py: Pascal-Text von stdin uebersetzen, Adressen der Variablen-Zugriffe zeigen."""
import sys,os,re
sys.path.insert(0,os.path.dirname(__file__))
from tpc import compile_pas
from z80dis import fmt
from rtlsyms import load
S=load()
names={a:v[0] for a,v in S.items() if 0x100<=a<0x20e2 and not v[0][-1].isdigit()}
def lab(src,opts=b' /E8FFF',show=True):
    com,out,r=compile_pas(src.encode('latin1'),opts=opts)
    if com is None or 'rror' in out:
        print(out);return None
    m=bytearray(65536);m[0x100:0x100+len(com)]=com
    end=int.from_bytes(m[0x20ef:0x20f1],'little')
    lines=[];pc=0x20e2
    while pc<end:
        n,t,tg,k=fmt(m,pc,names)
        x=''
        if k=='call' and names.get(tg) in('WRITECSTRING','LOADCSTRING'):
            l=m[pc+n];x=' DB %d,%r'%(l,bytes(m[pc+n+1:pc+n+1+l]).decode('latin1'));n+=1+l
        lines.append('%04X  %-12s %s%s'%(pc,m[pc:pc+n].hex(' ')[:11],t,x));pc+=n
    if show:print('\n'.join(lines))
    return m,end,lines
if __name__=='__main__':
    lab(sys.stdin.read())
