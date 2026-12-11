# Erstellt mit Claude Sonnet (Anthropic).
import sys
sys.path.insert(0,'tools'); sys.path.insert(0,'tpdecomp')
from rt2 import roundtrip
import rt2
d=open(sys.argv[1],'rb').read()
ok,diff,src=roundtrip(d,'out/cur.pas',verbose=False)
from tpver import compile_v
from main import decompile
s2,g=decompile(d); dc=g.dc
com,out=compile_v(s2.encode('latin1'),dc.ver.name,{'end':'%X'%dc.datahi})
print(len(diff))
# gruppiere
groups=[]
for a in diff:
    if groups and a-groups[-1][-1]<=2: groups[-1].append(a)
    else: groups.append([a])
for gr in groups:
    a=gr[0]; i=a-0x100
    print(hex(a),'..',hex(gr[-1]),'orig',d[i-2:gr[-1]-0x100+3].hex(' '),'| ours',com[i-2:gr[-1]-0x100+3].hex(' '))
print(hex(dc.main_start), hex(dc.codeend))
