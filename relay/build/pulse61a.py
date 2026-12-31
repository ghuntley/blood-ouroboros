import json
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return 'OVV'+json.dumps(s[:-1])+'\n'
wrap={'xenbln':encode}
labels={'xenbln':['XENBLN','XENBLN prefix expressions and automatic output / CPython WASI']}
def register(reg):
    reg('xenbln','python',['-B','/tools/pulse61a.py'],[
     ('$a6$+a1*a6','42\n'),('VB"MiX"','xim\n'),('V[1t3"ab"]','[ab, 3, true, 1]\n'),
     ('+α২','12\n'),(encode('Hi"\\\nthere\n'),'Hi"\\\nthere\n')],'esolangs.org/w/index.php?title=XENBLN&oldid=191823')
