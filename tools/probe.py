# Erstellt mit Claude Sonnet (Anthropic).
"""probe.py datei.pas : uebersetzen und ab 20E2 disassemblieren"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from tpc import compile_pas
from z80dis import fmt
from rtlsyms import load
S=load()
names={a:v[0] for a,v in S.items() if 0x100<=a<0x20e2 and not v[0][-1].isdigit()}
src=open(sys.argv[1],'rb').read()
com,out,r=compile_pas(src)
if com is None: print(out); sys.exit()
if 'rror' in out: print(out)
m=bytearray(65536);m[0x100:0x100+len(com)]=com
end=int.from_bytes(m[0x20ef:0x20f1],'little')
pc=0x20e2
while pc<end:
    n,t,tg,k=fmt(m,pc,names)
    x=''
    if k=='call' and names.get(tg) in('WRITECSTRING','LOADCSTRING'):
        l=m[pc+n];x='\n      DB %d,%r'%(l,bytes(m[pc+n+1:pc+n+1+l]).decode('latin1'));n+=1+l
    print('%04X  %-12s %s%s'%(pc,m[pc:pc+n].hex(' ')[:11],t,x));pc+=n
