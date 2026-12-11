# Erstellt mit Claude Sonnet (Anthropic).
import sys, re
sys.path.insert(0,'tools'); sys.path.insert(0,'tpdecomp')
from tpver import compile_v
from main import decompile
from z80dis import fmt
d=open(sys.argv[1],'rb').read()
lo=int(sys.argv[2],16); hi=int(sys.argv[3],16)
src,g=decompile(d); dc=g.dc
com,out=compile_v(src.encode('latin1'),dc.ver.name,{'end':'%X'%dc.datahi})
def mem(b): return bytearray(b'\0'*0x100)+bytearray(b)
mo,mc=mem(d),mem(com)
def listing(m,lo,hi):
    pc=lo; r=[]
    while pc<hi:
        k,t,tg,kk=fmt(m,pc,dc.RTL); r.append((pc,re.sub(r'[0-9A-F]{4}H','ADDR',t))); pc+=k
    return r
a=listing(mo,lo,hi); b=listing(mc,lo,hi)
i=0
while i<min(len(a),len(b)) and a[i][1]==b[i][1]: i+=1
print('erste abweichende Anweisung #',i)
for x in a[max(0,i-4):i+6]: print('orig %04X %s'%x)
for x in b[max(0,i-4):i+6]: print('ours %04X %s'%x)
