"""Compact emitters with a separate dynamic substitution for each new stage."""
from collections import Counter
from functools import lru_cache
import json
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
plans=[(22,'kova',['fourq26'],'lythra'),(22,'nanoscript',['holy26'],'faithmm'),(22,'oglang',['kalg26'],'toyelliot')]
letters='子丑寅卯辰巳午未申酉戌亥甲乙丙丁戊己庚辛壬癸天地人日月星'
digits='零一二三四五六七八九十'
def assign(var,n):
 t='赋'+var+digits[int(str(n)[0])]
 for v in str(n)[1:]:
  t+='乘'+var+'十'
  if v!='0':t+='加'+var+digits[int(v)]
 return t
def ident(n):return 'v'+str(n)
def setup(k,counts):
 if k=='kalg26':
  common=dict(zip([c for c,_ in counts.most_common()],letters[:-1]))
  init=''.join(assign(v,ord(c)) for c,v in common.items())
  return init,'',{c:('赋出'+common[c] if c in common else assign(letters[-1],ord(c))+'赋出'+letters[-1]) for c in counts}
 if k=='fourq26':
  def fq(n):
   if n<9 or len(str(n))>1 and set(str(n))=={'4'}:return f'{n+1000} 1000 2 5 '
   return f'{n} 5 '
  return '','0',{c:fq(ord(c)) for c in counts}
 if k=='holy26':
  return '†god\n'+''.join('fuckint '+ident(ord(c))+' = '+str(ord(c))+';\n' for c in sorted(counts)),'†devil',{c:'printhishit('+ident(ord(c))+');' for c in counts}
 raise ValueError(k)
class Source(str):pass
def generate(k,s):
 if k=='holy26':s=s.encode().decode('latin1')
 counts=Counter(s.replace(D,'')+abc)
 if k=='kalg26':
  counts=Counter({c:len(s)+100-i for i,c in enumerate(abc)})+Counter({c:v for c,v in counts.items() if c not in abc})
 head,tail,codes=setup(k,counts)
 val=D.join(t.translate(str.maketrans(codes)) for t in s.split(D))
 o=Source(head+val+tail+'\n')
 o.raw=s;o.head=head;o.tail=tail;o.codes=codes
 return o
def field(s,k):
 _,_,mapping=setup(k,Counter(abc))
 return s.translate(str.maketrans(mapping))
def host(p,n):
 counts=Counter(p.raw.replace(D,'')+abc)
 avoid=set(abc+''.join(p.codes.values()))
 keys=[c for c in 'ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPRSTUWY' if c not in avoid]
 if n=='oglang':keys=keys[:-3]
 codes=dict(zip([c for c,v in counts.most_common()],keys+[a+c for a in (',:!' if n=='oglang' else '.,:!' if n=='nanoscript' else '.,;:') for c in keys]))
 assert len(codes)==len(counts),(n,len(codes),len(counts))
 src=D.join(t.translate(str.maketrans(codes)) for t in p.raw.split(D))
 pairs=[(c,codes[c]) for c in abc]+[(codes[c],p.codes[c]) for c in sorted(counts,key=lambda c:(-len(codes[c]),counts[c]))]
 if n=='kova':
  js="'"+src+"'"
  prefix=''
  for idx,(a,b) in enumerate(pairs):
   if idx and idx%80==0 and len(pairs)>100:
    prefix+='let piece'+str(idx)+'='+js+';'
    js='piece'+str(idx)
   js="join(split("+js+",'"+a+"'),'"+b+"')"

  return prefix+"print("+js+"+'0')\n"
 if n=='oglang':
  def nums(s):return 'String.fromCharCode('+','.join(str(ord(c)) for c in s)+')'
  head='+'.join(nums(p.head[i:i+40]) for i in range(0,len(p.head),40))
  runs=[]
  for token,(symbol,_) in zip('UWY',counts.most_common(3)):
   pattern=codes[symbol]*16
   if src.count(pattern)>1000:
    assert token not in src and token not in codes.values()
    src=src.replace(pattern,token)
    runs.append((token,pattern))
  pairs=runs+pairs
  js=head+"+'"+src+"'"+''.join(".replaceAll("+nums(a)+","+nums(b)+")" for a,b in pairs)
  return "fn main()->void{print("+js+");}\n"
 if n=='nanoscript':
  js=json.dumps(p.head,ensure_ascii=False)+'+'+json.dumps(src)+''.join('.replaceAll('+json.dumps(a)+','+json.dumps(b)+')' for a,b in pairs)+'+'+json.dumps(p.tail,ensure_ascii=False)
  return 'return '+js+';\n'
 raise ValueError(n)
wrap={ks[0]:lambda s,k=ks[0]:generate(k,s) for _,n,ks,t in plans}
hosts={n:lambda p,n=n:host(p,n) for _,n,ks,t in plans}
labels={}
def hf(s):return '†god\n'+s+'\n†devil'
records={
 'fourq26':('FourQueue',84169,'FIFO arithmetic, divide/execute, counted replay and repetition under documented any-ints/no-prng options',[
 ('444 44 444 44 4 44 4 4 44 444 44444 444 4 4 4 4','e'),
 ('90 25 2 5 0','A'),('11 11 3 5','y'),('100 100 18 9 4 4 54 8 5 5','66')],'4'),
 'holy26':('HolyFuck',167417,'Integer declarations, destructive arithmetic and byte output',[
 (hf('fuckint a = 60; fuckint b = 5; fuckadd(a,b);printhishit(a);'),'A'),
 (hf('fuckint64 big = 322\nprinthishit(big)'),'B'),
 (hf('fuckint x = 23;fuckint b = 3;fuckmul(x,b);printhishit(x);fucksub(x,b);printhishit(x);'),'EB')],hf('printhishit(y);')),
 'kalg26':('Kalgarn',133851,'Chinese three-character register instructions, assignment, addition, subtraction, multiplication and output',[
 ('赋子八\n加子子\n赋丑子\n加丑丑\n赋寅丑\n加寅寅\n赋甲八\n加甲寅\n赋出甲','H'),('赋日七乘日十减日五赋出日','A'),
 ('赋乙六乘乙十加乙六赋出乙加乙一赋出乙','BC')],'加子猫')}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,r,d,cases,failure) in records.items()}
tests={k:v[3] for k,v in records.items()}
bad={k:v[4] for k,v in records.items()}
def register(reg):
 from urllib.parse import quote
 for k,(name,rev,desc,cases,failure) in records.items():
  reg(k,'python',['-B','/tools/sun56026a.py',k],cases,'esolangs.org/w/index.php?title='+quote(name)+'&oldid='+str(rev))
