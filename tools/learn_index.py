# Erstellt mit Claude Sonnet (Anthropic).
"""Lernt Index-Korrektur (Untergrenze) und Stride-Skalierung des TP3-Compilers per Probekompilierung."""
import sys,os,re,json
sys.path.insert(0,os.path.dirname(__file__))
from tpc import compile_pas
def code_of(src):
    com,out,r=compile_pas(src.encode(),opts=b' /E8FFF')
    if com is None or 'Error' in out: raise Exception(out[-300:])
    m=bytearray(65536);m[0x100:0x100+len(com)]=com
    end=int.from_bytes(m[0x20ef:0x20f1],'little')
    return bytes(m[0x20fc:end-3])   # ohne JP HALT
def dump(b): return b.hex()
res={'lo':{},'stride':{}}
# Variablen: i integer bei 8F75, a: nach Deklaration
base="program t;\nvar i,x:integer;\n"
for lo in list(range(-12,40))+[100,127,128,255,256,300,-100,-128,-129,-300,1000]:
    src=base+"a:array[%d..%d] of byte;\nbegin x:=a[i] end.\n"%(lo,lo+3)
    c=code_of(src)
    # c: LD HL,base PUSH HL LD HL,(i) <adj> POP DE ADD HL,DE LD L,(HL) LD H,0 ...
    i0=c.index(b'\x2a')  # LD HL,(i)
    j=c.index(b'\xd1\x19')  # POP DE ADD HL,DE
    adj=c[i0+3:j]
    res['lo'][lo]=adj.hex()
    print(lo,adj.hex())
for s in range(1,130):
    src=base+"a:array[0..2,0..%d] of byte;\nbegin x:=a[i,1] end.\n"%(s-1)
    c=code_of(src)
    i0=c.index(b'\x2a')
    j=c.index(b'\xd1\x19',i0)
    sc=c[i0+3:j]
    res['stride'][s]=sc.hex()
json.dump(res,open('tools/index_patterns.json','w'))
print({k:v for k,v in list(res['stride'].items())[:20]})
