D='__INSERT_TABLE__'
def enc(c):
    n=ord(c)
    return min(('?'*(n//k)+'('+'?'*k+')'+'?'*(n%k) for k in range(1,15)),key=len)+'!(!)'
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
def emit(s):
    assert s.isascii()
    o=Link(D.join(map(table,s.split(D))))
    o.raw=s
    return o
def parent(s):
    a,b=s.raw.split(D)
    d='"'+D+'"'
    for c in '0123456789abcdefX':d='(:replace '+d+' "'+c+'" "'+enc(c)+'")'
    return '(:concat '+lit(a)+' '+d+' '+lit(b)+')\n'
from collections import Counter
def lit(s):
    keys='abcdefghijklmnopqrstuvwxyz0123456789'
    tags=list(keys)+[':'+c for c in keys]+['%'+c for c in keys]+['^'+c for c in keys]
    mapping={c:k for (c,n),k in zip(Counter(s).most_common(),tags)}
    z='"'+s.translate(str.maketrans(mapping))+'"'
    for c in reversed(mapping):z='(:replace '+z+' "'+mapping[c]+'" "'+enc(c)+'")'
    return z
class Link(str):pass
cases=[('????????(????????)?!','A'),('?????????(????????)!?!!','HII'),('????(????(????))??!(!)????????(????????)!','B@'),(emit('hi\n'),'hi\n')]
bad=[b'??(!?)',b'(??']

wrap={'multloop00':emit}
labels={'multloop00':['(?!)','Accumulator with nested multiplication loops / C WASI']}
def register(reg):
    reg('multloop00','ivy50600d',[],cases,'esolangs.org/wiki/(%3F!)')
