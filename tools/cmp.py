# Erstellt mit Claude Sonnet (Anthropic).
import sys,os
here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,here);sys.path.insert(0,os.path.join(os.path.dirname(here),'tpdecomp'))
from tpc import compile_pas
from main import decompile
from z80dis import fmt
def run(path):
    d=open(path,'rb').read()
    src,g=decompile(d)
    com,out,r=compile_pas(src.encode('latin1'),opts=(' /E%X'%g.dc.datahi).encode())
    return d,com,src,out,g
def lines(b,a,e):
    m=bytearray(65536);m[0x100:0x100+len(b)]=b;pc=a;o=[]
    while pc<e:
        k,t,_,_=fmt(m,pc);o.append((pc,t));pc+=k
    return o
if __name__=='__main__':
    d,com,src,out,g=run(sys.argv[1])
    print(out.strip().split('\n')[-3:])
    end=g.dc.codeend
    a=lines(d,g.dc.first,end);b=lines(com,g.dc.first,end)
    n=0
    for (pa,ta),(pb,tb) in zip(a,b):
        if ta!=tb:
            print(hex(pa),ta,'|',hex(pb),tb);n+=1
            if n>int(sys.argv[2] if len(sys.argv)>2 else 8):break
