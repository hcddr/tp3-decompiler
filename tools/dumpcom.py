# Erstellt mit Claude Sonnet (Anthropic).
import sys
sys.path.insert(0,'tools')
from z80dis import fmt
from rtlsyms import load
S=load()
names={a:v[0] for a,v in S.items() if 0x100<=a<0x20e2 and not v[0][-1].isdigit()}
INL={'WRITECSTRING','LOADCSTRING','WRITECSTR1'}  # followed by len+bytes / or 1 byte
d=open(sys.argv[1],'rb').read()
m=bytearray(65536);m[0x100:0x100+len(d)]=d
pc=int(sys.argv[2],16);end=int(sys.argv[3],16)
while pc<end:
    n,t,tg,k=fmt(m,pc,names)
    print('%04X  %-12s %s'%(pc,m[pc:pc+n].hex(' '),t))
    pc+=n
    if k=='call' and names.get(tg)=='WRITECSTRING':
        l=m[pc];print('%04X  %-12s DB %d,%r'%(pc,m[pc:pc+1+l].hex(' ')[:11],l,bytes(m[pc+1:pc+1+l]).decode('latin1')));pc+=1+l
    elif k=='call' and names.get(tg)=='LOADCSTRING':
        l=m[pc];print('%04X  %-12s DB %d,%r'%(pc,m[pc:pc+1+l].hex(' ')[:11],l,bytes(m[pc+1:pc+1+l]).decode('latin1')));pc+=1+l
