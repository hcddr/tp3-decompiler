# Erstellt mit Claude Sonnet (Anthropic).
import sys,re;sys.path.insert(0,'tools')
from tpc import compile_pas
from z80dis import fmt
def run(src):
    """Return mapping name->address by scanning assignment 'name:=<n>' statements: use distinct constants."""
    com,out,r=compile_pas(src.encode(),opts=b' /E8FFF')
    if com is None or 'Error' in out: print(out);return
    m=bytearray(65536);m[0x100:0x100+len(com)]=com
    end=int.from_bytes(m[0x20ef:0x20f1],'little')
    res={};pc=0x20fc;last=None
    while pc<end:
        n,t,tg,k=fmt(m,pc)
        mm=re.match(r'LD HL,([0-9A-F]{4})H',t)
        if mm: last=int(mm.group(1),16)
        mm=re.match(r'LD \((8[0-9A-F]{3})H\),(HL|A)',t)
        if mm and last is not None and 0<last<200: res.setdefault(last,int(mm.group(1),16))
        if k and k!='call': pass
        pc+=n
    return res,out.strip().split('\n')[-1]
if __name__=='__main__':
    print(run(sys.stdin.read()))
