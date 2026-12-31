from collections import Counter
from teamjsw import lit
from functools import lru_cache
D='__INSERT_TABLE__'
class Program(str):pass
@lru_cache(maxsize=256)
def emit(c):
    return '>'+str(ord(c))+'.<'+str(ord(c))
def expand(s):return ''.join(map(emit,s))
def multi(s):
    assert s.count(D)==1 and s.isascii()
    init=''.join('>'+str(i)+'+'*i+'<'+str(i) for i in sorted(set(map(ord,s+'0123456789abcdefX'))))
    x=Program(init+D.join(map(expand,s.split(D))))
    x.target=s
    return x
def spel(x,cap=60):
    a,b=x.target.split(D)
    init=x[:len(x)-len(expand(a))-len(D)-len(expand(b))]
    q=lambda s:lit(s,'spel')
    data=q(D)
    trans={}
    for i in range(10):
        data+='.replace('+q(str(i))+','+q(chr(65+i))+')'
        trans[str(i)]=chr(65+i)
    for c in 'abcdefX':trans[c]=c
    codes=iter('KLMNOPQRSTUVWYZghijklmnopqrstuvwxyz!:;?%@#~$&{}[]()=| ')
    for c,_ in Counter(a+b).most_common(cap):
        if c not in trans:
            key=next(codes,None)
            if not key:break
            trans[c]=key
    static=lambda s:q(''.join(trans[c] if c in trans else emit(c) for c in s))
    base='('+static(a)+'+'+data+'+'+static(b)+')'
    for c,key in sorted(trans.items(),key=lambda pair:pair[0] in 'abcdef0123456789X'):
        base+='.replace('+q(key)+','+q(emit(c))+')'
    return q(init)+'+'+base
wrap={'multilat':multi,'spel':spel}
labels={'multilat':['Multilateral','Hakerh400 / WASI C port (upstream WIP)']}
def register(reg):
    reg('multilat','teamjsmulti',[],[('++> #'+('+'*64)+'<2[>2+<2-]>2.','B'),('>3++++[>0'+('+'*20)+'<0-]>.','P')],'github.com/Hakerh400/esolangs/tree/ea6474c39be47e9aa20e82841f081a5e454865f2/src/langs/multilateral')
