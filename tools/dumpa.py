# Erstellt mit Claude Sonnet (Anthropic).
import sys
sys.path.insert(0,'tpdecomp')
from decomp import Decompiler
from z80dis import fmt
dc=Decompiler(open(sys.argv[1],'rb').read())
pc=int(sys.argv[2],16);end=int(sys.argv[3],16)
while pc<end:
    k,t,tg,kk=fmt(dc.m,pc,dc.RTL)
    x=''
    if kk=='call' and dc.RTL.get(tg) in ('WRITECSTRING','LOADCSTRING'):
        l=dc.m[pc+k]; x=' DB %d,%r'%(l,bytes(dc.m[pc+k+1:pc+k+1+l]).decode('latin1')); k+=1+l
    print('%04X %-12s %s%s'%(pc,dc.m[pc:pc+k].hex(' ')[:11],t,x));pc+=k
