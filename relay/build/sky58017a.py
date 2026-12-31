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
import comet04c
def tag(c):return '.'+str(ord(c))+' '
def say(c):return 'SAY '+tag(c)
def push(text):
    assert not set('[]|"').intersection(text)
    return ''.join(c+'[' for c in text)
def cot(c):return push(say(c))
end='PAUSE SAY ^'
def tagprog(s):
    assert s.endswith("\n")
    r=emit(s[:-1],tag,"",".10\n^");r.raw=s;return r
def lyth(s):return emit(s.raw,say,'',end)
def cotwo(s):return emit(s.raw,cot,'',push(end))
def table(d,name):return emit(d,{'cotwo17':cot,'lyth17':say,'acytag17':tag}[name])
def scenic(s):
    body,rules=pack(s.raw,cot)
    # Substitute common static pairs before expanding table letters.
    left,right=body.split(D)
    for token in '!%&*+,-./:;<=>?@^{}|~$':
        frequencies=Counter(x[j:j+2] for x in (left,right) for j in range(len(x)-1))
        pair,n=frequencies.most_common(1)[0]
        if n<=42:break
        left,right=left.replace(pair,token),right.replace(pair,token)
        rules.insert(0,(token,pair))
    body=left+D+right
    return 'ego = new Object\ns = '+repr(str(body))+'\n'+''.join('s = s.replace('+repr(a)+', '+repr(b)+')\n' for a,b in rules)+'print(s + '+repr(push(end))+', end="")\n'
labels={'cotwo17':['Cotwo','Two-op stack evaluator / C WASI']}
wrap={'cotwo17':cotwo}
controls=[('A[B[C[','ABC'),('45|[',''),('45|[[','9'),('abc|]A[','A'),('XY"[ZA[','A')]
bad=['|[',']']
def register(reg):
    def prior(k,v,args,t,r):reg(k,v,['-B','/tools/sky58017a/main.py'],t+[('ego = new Object\nprint("kick".replace("k","t"))','tict\n')],r)
    comet04c.register(prior)
    reg('cotwo17','sky58017a',[],controls,'esolangs.org/w/index.php?title=Cotwo&oldid=192898')
