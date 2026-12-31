import json,string,collections
import atlas26g,atlas41d,atlas48a
A='0123456789abcdefX'
D='__INSERT_TABLE__'
class Frame(str):pass
def emit(s,fn,head='',tail=''):
 assert s.isascii()
 z=Frame(head+D.join(x.translate({i:fn(chr(i)) for i in range(128)}) for x in s.split(D))+tail)
 z.o=s
 return z
def first(c):return 'F '+str(ord(c))+'\nS\nF '+str(ord(c))+'\n'
def fear(c):return 'r'+'+'*(ord(c)-32)+'-'*(32-ord(c))+'o'
alpha=A+''.join(chr(i) for i in range(128) if chr(i) not in A)
def walk(c):
 n=alpha.index(c)-8
 return '>'*n+'<'*(-n)+'.'+'<'*n+'>'*(-n)
def tierinit(s):
 n=max(alpha.index(c) for c in s.replace(D,'')+A)+1
 return '1 '+'>'.join('+'*ord(c) for c in alpha[:n])+'<'*(n-9)
def path(c):
 i=alpha.index(c)
 return (0,i) if i<9 else (1+(i-9)//9,(i-9)%9)
def tree(c):
 a,b=path(c)
 return '芽'+'右'*a+'芽'+'右'*b+'出根根'
def forest(s):
 # Seed 9 leaves per branch, with the table characters nearest the root.
 n=max(alpha.index(c) for c in s.replace(D,'')+A)+1
 return '芽'+'右'.join('芽'+'右'.join('+'*ord(c) for c in alpha[i:min(i+9,n)])+'根' for i in range(0,n,9))+'根'
def first560(s):return emit(s,first)
def longplay560(s):return emit(s,walk,tierinit(s),':')
def birch560(s):return emit(s,tree,forest(s))
def fear560(s):return emit(s,fear)
q=json.dumps
def aliases(s,ban=''):
 chars=A+''.join(c for c,_ in collections.Counter(s.replace(D,'')).most_common() if c not in A)
 keys=A+''.join(c for c in string.ascii_letters+string.digits+'!#%&*,-/:;=?@[]^_~+' if c not in A+ban+'DGYK')
 return chars,keys
def replace(s,fn,poolban):
 chars,keys=aliases(s,poolban)
 keys=keys[len(A):]
 pool=list(keys[:-4])+[a+b for a in keys[-4:] for b in keys[:-4]]
 assert len(chars)<=len(pool)
 mp=dict(zip(chars,pool))
 body=D.join(''.join(c if c in A else mp[c] for c in t) for t in s.split(D))
 rules=[(x,mp[x]) for x in A]+[(mp[x],fn(x)) for x in reversed(chars)]
 return body,rules
def pizza(s):
 if not hasattr(s,'o'):return atlas26g.encode(s)
 v,pairs=replace(s.o,first,'FS')
 return atlas26g.main('String x = '+q(v)+''.join('.replace('+q(a)+','+q(b)+')' for a,b in pairs)+'; System.out.print(x);')
def lookup(s,f):
 chars,keys=aliases(s)
 # Lower-frequency punctuation uses itself except reserved outer syntax.
 keys+='(){}.|<>$'
 if f==fear:keys+=' '+chr(34)+chr(39)+chr(96)+chr(92)
 assert len(chars)<=len(keys),(len(chars),len(keys))
 enc=dict(zip(chars,keys))
 body=D.join(t.translate(str.maketrans(enc)) for t in s.split(D))
 tab=['']*max(ord(x) for x in enc.values())
 for c,k in enc.items():tab[ord(k)-1]=f(c)
 return q(body),','.join(map(q,tab))
def clu(s):
 if not hasattr(s,'o'):return atlas41d.encode(s)
 body,tab=lookup(s.o,walk)
 return atlas41d.HEADER+'src: string := '+body+'\nrows: array[string] := array[string]$['+tab+']\nstream$puts(po,'+q(tierinit(s.o))+')\nfor i: int in int$from_to(1,string$size(src)) do\nstream$puts(po,rows[char$c2i(src[i])])\nend\nstream$puts(po,":")\n'+atlas41d.END
def obj(s):
 if not hasattr(s,'o'):return atlas48a.encode(s)
 body,tab=lookup(s.o,fear)
 return atlas48a.main('dest := FileStream.stdout\nv := '+body+'\nrows := ['+tab+']\nevery c := !v do dest.writes(rows[ord(c)])')
prior={'pizza':pizza,'clu':clu,'objecticon':obj}
wrap={f.__name__:f for f in (fear560,longplay560,first560)}
def table(d,k):
 fn=dict(fear560=fear,birch560=tree,longplay560=walk,first560=first)[k]
 return d.translate({ord(c):fn(c) for c in A})
labels={
 'fear560':['Fear','ASCII accumulator, shift, reset and jump / WASI SDK 35'],
 'longplay560':['Longplayer','Prime-period shared tape and skip scheduler / WASI SDK 35'],
 'first560':['First','Ordered integer set, labels, transfer and character output / WASI SDK 35']}
tests={
 'fear560':[('++o---o','"\x1f'),('++++or+o','$!'),('++o--oo','"  ')],
 'longplay560':[('1 ++?+.:','\x03'),('1 +!+.:','\x01'),('2 +.:','\x01\x02')],
 'first560':[('I 68\nI 65\nS\nF 65\nS','AD'),('i 67\nt 7 67\nF 65\n7\ns','C'),('I 90\nF 90\nS\nI 65\nS','')]}
extra={
 'pizza':(atlas26g.main('System.out.print("aba".replace("b","C"));'),'aCa'),
 'clu':(atlas41d.HEADER+'xs: array[string] := array[string]$["a","B"]\nstream$puts(po,xs[1+1])\n'+atlas41d.END,'B'),
 'objecticon':(atlas48a.main('v := "!"\nrows := ['+','.join(q('T') for _ in range(33))+']\nevery c := !v do FileStream.stdout.writes(rows[ord(c)])'),'T')}
bad={'fear560':'++?','first560':'I x\nS','longplay560':'1 +z:','birch560':'++「'}
def register(reg):
 def extend(k,v,args,t,r):reg(k,v,['-B','/tools/sun56022a/'+k+'.py'],t+[extra[k]],r)
 for mod in [atlas26g,atlas41d,atlas48a]:mod.register(extend)
 for k in labels:
  name=labels[k][0]
  reg(k,'sun56022a',[k],tests[k],'esolangs.org/wiki/'+('%E6%A8%BA%E6%9C%A8' if k=='birch560' else name))
