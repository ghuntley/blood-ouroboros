import string,json
from collections import Counter
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def emit(s,fn,head='',tail=''):
    assert s.isascii()
    m={ord(c):fn(c) for c in set(s.replace(D,''))}
    t=Source(head+D.join(x.translate(m) for x in s.split(D))+tail)
    t.raw=s
    return t
def pack(s,fn):
    chars=A+''.join(c for c,n in Counter(s.replace(D,'')).most_common() if c not in A)
    used=A+''.join(map(fn,chars))
    pool=''.join(x for x in string.ascii_letters+'_' if x not in used)
    names=list(pool[:-8])+[a+b for a in pool[-8:] for b in pool[:-8]]
    keys=dict(zip(chars,names))
    assert len(chars)==len(keys)
    return emit(s,keys.__getitem__),[(c,keys[c]) for c in A]+[(keys[c],fn(c)) for c in reversed(chars)]
import comet39a
def tern(n):return (tern(n//3)+' ' if n>=3 else '')+('the','that','this')[n%3]
def index(c):return A.index(c) if c in A else ord(c)+len(A)
def num(n):return "'s "+tern(n)+' dog'
def output(c):return "Ayo what"+num(index(c))+' doin? '
def head(s):
    return ''.join("What"+num(index(c))+", but what"+num(ord(c))+" doin? " for c in sorted(set(s.replace(D,A))))
def dog(s):return emit(s,output,head(s),'\n')
def table(d,name):return emit(d,output)
def oxygene(s):
    body,rules=pack(s.raw,output)
    def q(t):return "'"+t.replace("'","''")+"'"
    return comet39a.oxy('var txt := '+q(body)+';\n'+''.join('txt := txt.Replace('+q(a)+', '+q(b)+');\n' for a,b in rules)+'writeLn('+q(head(s.raw))+' + txt);')
labels={'dog17':["What's the dog doin?",'Ternary addresses, arithmetic and output / C WASI']}
wrap={'dog17':dog}
controls=[("What's the dog, but what's this this the the dog doin? Ayo what's the dog doin?",'H'),("What's that dog, but what's that the dog uh is this dog doin? Bro what's that dog doin?",'6'),("What's the dog, but what's that dog doin? What's that dog, but what do the dog um is this dog doin? Bro what do the dog doin?",'3')]
bad=["Ayo what's dog doin?","Bro what's three dog doin?"]
def register(reg):
    def prior(k,v,args,t,r):
        if k=='oxygene':reg(k,v,['-B','/tools/sky58017d/oxygene.py'],t+[(comet39a.oxy("var t := 'dab';\nwriteLn(t.Replace('a','o'));"),'dob\n')],r)
    comet39a.register(prior)
    reg('dog17','sky58017d',[],controls,'esolangs.org/w/index.php?title=What%27s_the_dog_doin%3F&oldid=84799')
