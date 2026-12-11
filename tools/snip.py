# Erstellt mit Claude Sonnet (Anthropic).
"""snip.py: jede Zeile der Datei = eine Anweisung; zeigt erzeugten Code des Hauptprogramms."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from tpc import compile_pas
from z80dis import fmt
from rtlsyms import load
S=load()
names={a:v[0] for a,v in S.items() if 0x100<=a<0x20e2 and not v[0][-1].isdigit()}
HDR=open(sys.argv[1]).read().split('---')[0]
stm=[l for l in open(sys.argv[1]).read().split('---',1)[1].split('\n') if l.strip()]
for s in stm:
    src=HDR+'begin\n'+s+'\nend.\n'
    com,out,r=compile_pas(src.encode('latin1'),opts=b' /E8FFF')
    if com is None or 'Error' in out:
        print('##',s,'\n',out.strip().split('\n')[-4:]);continue
    m=bytearray(65536);m[0x100:0x100+len(com)]=com
    end=int.from_bytes(m[0x20ef:0x20f1],'little');pc=0x20fc
    if m[pc]==0xC3: pc=int.from_bytes(m[pc+1:pc+3],'little')
    ops=[]
    while pc<end:
        n,t,tg,k=fmt(m,pc,names)
        if k=='call' and names.get(tg) in('WRITECSTRING','LOADCSTRING'):
            l=m[pc+n];t+=' DB %d,%r'%(l,bytes(m[pc+n+1:pc+n+1+l]).decode('latin1'));n+=1+l
        ops.append('%04X %s'%(pc,t));pc+=n
    print('##',s);print('   '+'\n   '.join(ops[:-1]))
