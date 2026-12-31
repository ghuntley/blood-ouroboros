# SPDX-License-Identifier: 0BSD
from functools import partial
from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
plans=[(4,'six10','bsone21','kryoss'),(4,'locrian','preg21','charon'),(18,'badlang2','oisc221','emesh'),(12,'ypsh','xero21','zensigil'),(22,'rattled','homerow21','kira')]
class Frame(str):pass
def index(i):
 p=''
 while i:
  i,j=divmod(i-1,5)
  p+=['+()','-()','.()','?()','[]'][j]
 return p
def word(k,i):
 if k=='oisc221':return str(i+2)+' 0 '
 if k=='preg21':return '.('+index(i)+')'
 if k=='bsone21':
  n=(i+5)//12
  delta=i-12*n
  return 'E'*(n-6)+'L'*(6-n)+'+'*delta+'-'*(-delta)+'O'+'-'*delta+'+'*(-delta)+'L'*(n-6)+'E'*(6-n)
 if k=='homerow21':
  seq=['a'*i+'k']
  for j in range(3,17):
   count,r=divmod(i,j)
   if count:seq.append('a'*count+'lsf'+'a'*j+'fffflf'+'a'*r+'k')
  return min(seq,key=len)
 if k=='xero21':return ''.join('^$v' if b=='1' else '$' for b in format(i,'08b'))
 raise ValueError(k)
def table(d,k):return d.translate({ord(c):word(k,ord(c)) for c in set(d)})
def source(k,s):
 x=s.encode().decode('latin1');a='';b='\n'
 if k=='oisc221':
  assert s.isascii()
  a='2 -130 '+' '.join(map(str,range(128)))+' ';b='0 0\n'
 if k=='preg21':
  a=''.join(('+('+index(i)+')')*i for i in sorted(set(map(ord,x+abc))))
  b=''
 if k=='bsone21':
  a='>'+''.join('+'*(n*12)+'E' for n in range(22))+'L'*16;b='X\n'
 if k=='homerow21':b=';\n'
 if k=='xero21':a='{^|'+'{|'*4;b='}'*5+'\n'
 t=Frame(a+D.join(table(y,k) for y in x.split(D))+b)
 t.raw=x;t.a=a;t.b=b
 return t
def emit(h,k,t):
 chars=Counter(t.raw.replace(D,'')+abc)
 alphabet=set(''.join(word(k,ord(c)) for c in chars))
 avail='hijklmnopqrstuvxyzBCDEFGHIJKLMNOPRSTUVWY_'
 pool=[c for c in avail if c not in alphabet]
 codes=iter(head+c for head in ('','!','%',':','_','|',';','?','/') if head not in alphabet and head not in pool for c in pool)
 alias={c:c for c in abc if c not in alphabet}
 for c in sorted(chars,key=lambda c:(-chars[c],c)):
  if c not in alias:alias[c]=next(codes)
 data=D.join(x.translate(str.maketrans(alias)) for x in t.raw.split(D))
 rules=[(c,alias[c]) for c in abc if c in alphabet]
 rules.extend((x,word(k,ord(c))) for c,x in sorted(alias.items(),key=lambda kv:(-len(kv[1]),chars[kv[0]] if kv[0] not in abc else 9999999)))
 assert 'g' not in alphabet and 'Z' not in alphabet and 'Z' not in t.a
 return host(h,'g'+data+'Z',rules+[('g',t.a),('Z',t.b[:-1])])
wrap={k:partial(source,k) for i,h,k,t in plans}
hosts={h:partial(emit,h,k) for i,h,k,t in plans}
def host(h,data,rules):
 # The upstream Citrine run compressor requires at least one caret.
 if h=='badlang2':rules=rules+[('^','!')]
 q='"' if h in ['locrian','badlang2'] else "'"
 def lit(s):return q+s+q
 e=lit(data)
 for a,b in rules:
  x,y=lit(a),lit(b)
  if h=='locrian':e='string:replace('+e+','+x+','+y+')'
  elif h=='badlang2':e='string#replace('+e+','+x+','+y+')'
  else:e+='.replace('+x+','+y+')'
 if h=='locrian':return e
 if h=='badlang2':return 'io#println('+e+')\n'
 return 'print('+e+')\n'
specs={
'bsone21':('BrainSpace 1.0',70674,'2D playfield, memory tape, changing direction and conditional skip',[('>+++OEX',chr(3)),('>V\n +\n O\n X',chr(1)),('>*Oppe+loX',chr(2))],'>LX'),
'preg21':('PREG',82234,'Program-indexed nonnegative registers, nesting, copy and conditional execution',[('+()+().()',chr(2)),('+(+())?(+()).()',chr(1)),('+(+())(+());(-()).(+()-())',chr(1))],'?(()'),
'oisc221':('OISC:2',96065,'Two-word direct and indirect address machine with integer memory and subtraction',[('4 0 0 0 65','A'),('7 6 6 0 0 0 68 2','B'),('-4 0 0 0 5 67','C')],'9 0'),
'homerow21':('Home Row',205615,'5×5 toroidal memory, counted loops, skip and destructive output',[('aajsk;',chr(1)),('aaalsfaafffflfk;',chr(6)),('aadddddfkffffk;',chr(0)+chr(2))],'aal;'),
'xero21':('XERO',103005,'Trit tape, nested try-catch, bounds exceptions and bit output',[('{^|{|{|{|{|$^$v$$^$v$$$}}}}}','H'),('{^|{|{|{|{|$^$$$$$$$}}}}}','\x7f'),('{^|{|{|{|{|$$$$$$$$}}}}}',chr(0))],'$')}
labels={k:[n,d+' subset / C WASI'] for k,(n,r,d,t,b) in specs.items()}
def register(reg):
 from urllib.parse import quote
 for k,(n,r,d,t,b) in specs.items():reg(k,'sky58021a',[k],t,'esolangs.org/w/index.php?title='+quote(n.replace(' ','_'))+'&oldid='+str(r))

 import pymuz24
 def reuse(name,vm,args,tests,ref):
  if name=='ypsh':
   reg(name,vm,['-B','/tools/sky58021a/yp.py'],tests,ref)
 pymuz24.register(reuse)
