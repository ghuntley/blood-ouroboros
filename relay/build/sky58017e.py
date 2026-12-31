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
import atlas13a
def name(c):return chr(96)+'f'+str(ord(c))+chr(96)
def output(c):return 'print '+name(c)+';'
q=chr(96)
stack=q+'::Stack'+q+'{}'
integer=q+'::Integer'+q+'{}'
def val(n):return (integer+'(')*(n+1)+')'*(n+1)
def head(s):
    chars=sorted(set(s.replace(D,A)))
    declarations=''.join('F'+name(c)+': '+stack+';' for c in chars)
    initialize=''.join('setfield '+name(c)+', '+stack+'();methodcall '+name(c)+'.'+q+'push'+q+'('+val(ord(c))+');' for c in chars)
    return q+'Writer'+q+'{'+declarations+'M'+q+'construct'+q+'<>['+initialize
tail='];}()\n'
def tennis(s):return emit(s,output,head(s),tail)
def table(d,name):return emit(d,output)
def elevenl(s):
    body,rules=pack(s.raw,output)
    def expands(text,rules):
        return json.dumps(text)+''.join('.replace('+json.dumps(a)+', '+json.dumps(b)+')' for a,b in rules)
    prefix=head(s.raw)
    rewrites=[('~',integer+'('),('!',')'*10),('%',q)]
    for a,b in rewrites:prefix=prefix.replace(b,a)
    rules=[(a,b.replace(q,'%')) for a,b in rules]+[('%',q)]
    return 'print('+expands(prefix,rewrites)+', end'+chr(39)+' "")\nV text = '+expands(body,rules)+'\nprint(text, end'+chr(39)+' "")\nprint("'+tail[:-1]+'")\n'
labels={'tennis17':['Classtennis','Constructor evaluation, fields and object messages / CPython WASI']}
wrap={'tennis17':tennis}
def demo(stmts):return q+'A'+q+'{M'+q+'construct'+q+'<>['+stmts+'];}()'
controls=[(demo('print '+val(6)+';'),'6'),(demo('print '+val(1)+'.'+q+'less than'+q+'('+val(2)+');'),'true'),(demo('print '+q+'::Boolean'+q+'{}().'+q+'not'+q+'();'),'true')]
bad=[demo('print '+q+'missing'+q+';'),demo('print '+val(2)+'.'+q+'pop'+q+'();')]
def register(reg):
    def prior(k,v,args,t,r):reg(k,v,['--std','--script','/tools/sky58017e/atlas13a.js'],t+[('print("abc".replace("a", "K"))','Kbc\n')],r)
    atlas13a.register(prior)
    reg('tennis17','python',['-B','/tools/sky58017e/main.py'],controls,'esolangs.org/w/index.php?title=Classtennis&oldid=111091')
