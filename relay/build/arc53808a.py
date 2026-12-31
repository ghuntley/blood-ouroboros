# SPDX-License-Identifier: 0BSD
import string,json
from collections import Counter
D='__INSERT_TABLE__'
A='0123456789abcdefX'
windows={14:'littlewing arcbace tinyjs',22:'humanlang arcnew kinokra',17:'outlang arcterc rizz',20:'ell arcinjuq fml'}
class Program(str):pass
def shishe():
 d={i:str(i) for i in range(10)}
 for i in range(10,256):
  d[i]=min((d[i-j]+str(j)+'+' for j in range(1,10)),key=len)
  for j in range(2,10):
   if i%j==0:d[i]=min(d[i],d[i//j]+str(j)+'*',key=len)
 return {n:v+'v' for n,v in d.items()}
sh=shishe()
alpha='0123456789ABCDEFGHIJKLM'
def bace(n):
 a=(225-n+16)//17
 assert 0<=a<17
 return '%02J'+alpha[a]+alpha[n-225+a*17]+'>'
def shconst(n):
 if n in sh:return sh[n][:-1]
 return shconst(n//9)+"9*"+(str(n%9)+"+" if n%9 else "")
def chars(k,n):
 if k=="arcshish":return shconst(n)+"v"
 if k=='arcbace':return bace(n)
 if k=='arcnew':return '!'*(n//10)+'I'*(n%10)+'O(~)'
 if k=='arcinjuq':return str(n+4)+' -2 2 0 '
 if k=='arcterc':return f'A {n}\nA -{n}\n'
 raise KeyError(k)
def bounds(k):
 if k=='arcnew':return '*IIIIIIIIII%','\n'
 if k=='arcinjuq':return '-3 -3 -3 132 '+''.join(str(i)+' ' for i in range(128)),'4 4 4 -1\n'
 return '',('\n' if k=='arcterc' else '')
def encode(d,k):return d.translate({ord(c):chars(k,ord(c)) for c in A})
def gen(s,k):
 assert (s.isascii() or k in ("arcshish","arcinjuq","arcnew")) and '\x00' not in s
 u,v=bounds(k)
 table={ord(c):chars(k,ord(c)) for c in set(s)}
 if k=='arcinjuq':
  wide=sorted(n for n in table if n>=128)
  u=' -3 -3 -3 '+str(132+len(wide))+' '+''.join(str(n)+' ' for n in [*range(128),*wide])
  for j,n in enumerate(wide):table[n]=chars(k,128+j)

 p=Program(u+D.join(t.translate(table) for t in s.split(D))+v)
 p.raw=s;p.key=k;p.table=table;p.head=u;return p
def host(s):
 k=s.key;source=s.raw
 freq=Counter(source.replace(D,'')); pool='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ!#$%&()*+,-./:;=?@^_|<>[]'
 outputs=''.join(chars(k,ord(c)) for c in set(source.replace(D,'')+A))
 pool=''.join(c for c in pool if c not in outputs+':')
 if k=='arcnew':pool=''.join(c for c in pool if c not in '#/')
 if k=='arcshish':pool=''.join(c for c in pool if c not in '#$%&')
 if k=='arcbace':pool=pool[:17]+' '+pool[17:]
 tokens=list(pool)+['~'+c for c in pool]
 order=[c for c,_ in freq.most_common() if c not in A]
 table=dict(zip(A+''.join(order),tokens))
 assert len(table)==len(order)+len(A)
 template=D.join(t.translate(str.maketrans(table)) for t in source.split(D))
 pairs=[(c,table[c]) for c in A]+[(table[c],s.table[ord(c)]) for c in reversed(order)]+[(table[c],chars(k,ord(c))) for c in A]
 pre,end=bounds(k)
 if k=='arcinjuq':
  template=' :'+template+chr(96);pairs.extend([(':',s.head[1:]),(chr(96),end[:-1])])
 if k=='arcnew':
  template=':'+template; pairs.append((':',pre))
 def q(t):
  z=json.dumps(t)
  return "'"+z[1:-1]+"'" if k=='arcterc' else z
 if k=='arcshish':
  long=[]
  for i,n in enumerate((16384,4096,1024,256,64,16,4)):
   run=table.get(chr(92),'')*n
   if run and run in template:
    token=':'+chr(71+i)+':'
    template=template.replace(run,token)
    long.append((token,':'+chr(72+i)+':' if n>4 else table[chr(92)]))
   elif long:
    token=':'+chr(71+i)+':'
    long.append((token,':'+chr(72+i)+':' if n>4 else table[chr(92)]))
  pairs=[(a,b*4) for a,b in long]+pairs
  return 'mut line := '+q(template)+' '+''.join('line := str_replace(line,'+q(c)+','+q(x)+') ' for c,x in pairs)+'line ->> print\n' 
 v=q(template)
 for c,x in pairs:
  if k=='arcnew':v+='.replace('+q(c)+','+q(x)+')'
  if k=='arcterc':v+='.replace('+q(c)+','+q(x)+')'
  if k=='arcinjuq':
   def word(text):
    names=['z'+str(ord(a)) for a in text]
    return names[0] if len(names)==1 else '(string '+' '.join(names)+')'
   v='(join (split '+v+' '+word(c)+') '+word(x)+')'
 if k=='arcbace':
  letters=' '+''.join(c for c in string.ascii_letters+string.punctuation if c not in A+'{}$?q/'+chr(34)+chr(39)+chr(92))
  table=dict(zip(order,letters))
  assert len(table)==len(order)
  template=D.join(t.translate(str.maketrans(table)) for t in source.split(D))
  codes=A+''.join(table[c] for c in order)
  assert len(set(codes))==len(codes)
  items='SPLIT('+q(':'.join(chars(k,ord(c)) for c in A+''.join(order)))+',":")'
  return '"" + JOIN(for ch in '+q(template)+' then '+items+'[INDEX_OF('+q(codes)+',ch)],"") + ""\n' 
 if k=='arcnew':
  return 'print '+v+'\n'
 if k=='arcterc':return 'print('+v+')\n'
 if k=='arcinjuq':
  keys=sorted(set(''.join(a+b for a,b in pairs)))
  names=' '.join('(z%d (to-string (to-character %d)))'%(ord(c),ord(c)) for c in keys)
  return '(println (let ('+names+') '+v+'))\n'
wrap={k:lambda s,k=k:gen(s,k) for _,k,_ in (w.split() for w in windows.values())}
overrides={w.split()[0]:host for w in windows.values()}
spec={
 'arcnew':('New',198361,'Unbounded accumulator tape with neighbor addition and loops'),
 'arcshish':('Shishe',207898,'Queue arithmetic, rotation and character output'),
 'arcterc':('Tercet',169955,'Byte cells, pointer selection and zero jumps'),
 'arcinjuq':('INJUQ',148980,'Memory-mapped add and branch, optional character I/O mode'),
 'arcbace':('Bace',168819,'Alternating-radix literal subset, labels and conditional skip')}
reference=spec.pop('arcshish')
labels={k:[n,info+' / CPython WASI'] for k,(n,_,info) in spec.items()}
tests={
 'arcnew':[('I'*65+'O','A'),('*'+'I'*8+'%'+'!'*8+'IO','A'),('III(~)'+'I'*66+'O','B'),('II(*II%~)*'+'I'*64+'O','D')],
 'arcshish':[('98*v','H'),('67*^','42'),('39r$^','3'),('27-^','5'),('98*v54*5*1+v','He')],
 'arcterc':[('A 52','4'),('M 2\nA 7\nA -7\nJ 6\nA 4\nM 1\nA 65','A'),('A -190\nA -66\nA 67','BC')],
 'arcinjuq':[('-3 -3 -3 8 72 73 0 0 4 -2 4 12 5 -2 5 -1','HI'),('12 13 12 4 12 -2 12 -1 0 0 0 0 60 5','A'),('12 13 14 8 12 -2 12 -1 14 -2 14 -1 60 7 67','C')],
 'arcbace':[('%02J90>%02J8C>','He'),('%02J8J>>%02J8M>','llo'),('%1/>%02JCB>',' '),('%02JC0>%02JDH>','\x15\x15')]}
negative=dict(arcnew='II?',arcshish='4q',arcterc='M 0',arcinjuq='4 -2 4',arcbace='%02Z11>')
def register(reg):
 for k,(n,rev,_) in spec.items():
  reg(k,'python',['-B','/tools/arc53808a/run.py',k],tests[k],f'esolangs.org/w/index.php?title={n}&oldid={rev}')
