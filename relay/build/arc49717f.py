import json
D='__INSERT_TABLE__'
def fixed(s,start,end):
    pieces=[]
    for c in s:
        n=ord(c)
        pieces.append((f'{n-start:+}' if n!=start else '')+'/')
        start=n
    if end!=None and end!=start:pieces.append(f'{end-start:+}')
    return ''.join(pieces)
def code(c):
    n=ord('A')+'0123456789abcdefX'.index(c)-42
    return f'+{n}/-{n}/'
def table(d):
    return d.translate({ord(c):code(c) for c in '0123456789abcdefX'})
def emit(s):
    l,r=s.split(D)
    return fixed(l,0,42)+D+fixed(r,42,None)+'\n'
def converge(s):
    l,r=s.removesuffix('\n').split(D)
    m={c:code(c) for c in '0123456789abcdefX'}
    return 'import Sys\nfunc main():\n    m := Dict'+json.dumps(m)+'\n    out := '+json.dumps(l).replace('include',r'\u0069nclude')+'\n    for c := "'+D+'".iter():\n        out += m[c]\n    Sys::println(out + '+json.dumps(r)+')\n'
wrap={'rewind17':emit}
labels={'rewind17':['Rewind','Counter, character output, conditional line reversal and named cells / CPython WASI']}
controls=[('+72/+29/+7//+3/-67/-12/+55/+24/+3/-6/-8/-67/','Hello, World!'),('+1if=1rewind1\n/46+','A'),('change x+70/change y+42/change x-1/','F*E'),('+97/rewind1\n/1+','ab')]
bad=['+bad','rewind2','-3/']
def register(reg):
    reg('rewind17','python',['-B','/tools/arc49717f/main.py'],controls,'esolangs.org/w/index.php?title=Rewind&oldid=160222')
