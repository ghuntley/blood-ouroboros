D='__INSERT_TABLE__'
def enc(c):return '+'+'L'.join('I' if digit=='1' else '' for digit in bin(ord(c))[2:])+'P'
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
def emit(s):
    assert s.isascii()
    v=Link(D.join(map(table,s.split(D)))+'\n')
    v.raw=s
    return v
def parent(s):
    keys='ghijklmnoprstuvwxyz'
    alpha='0123456789abcdefX'
    a,b=s.raw.split(D)
    common=Counter((a+b).translate(str.maketrans('','',alpha)))
    code=dict(zip((k for k,_ in common.most_common(len(keys))),keys))
    code.update({k:k for k in alpha})
    literal={i:code.get(chr(i),enc(chr(i))) for i in range(128)}
    def chars(seq):
        return 'concatenate('+','.join('char('+str(ord(c))+')' for c in seq)+')'
    body='substitute("'+a.translate(literal)+' '+D+' '+b.translate(literal)+'",char(32),"")'
    for c,k in code.items():
        body='substitute('+body+',char('+str(ord(k))+'),'+chars(enc(c))+')'
    return '@('+body+')\n'
from collections import Counter
class Link(str):pass
cases=[('ILLLLLLIPIPIP','ABC'),('ILLLILLLP+ILILLILLILIP','Hk'),('ILLLLLLIP(R)ILL LLLLIP','AA'),(emit('A!\n'),'A!\n')]
bad=[b'I(',b'U']

wrap={'lrip00':emit}
labels={'lrip00':['LRIP','LRIP shift, loop and stack interpreter / C WASI']}
def register(reg):
    reg('lrip00','ivy50600c',[],cases,'esolangs.org/wiki/LRIP')
