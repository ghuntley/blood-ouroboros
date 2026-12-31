# SPDX-License-Identifier: 0BSD
from functools import partial
from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
plans=[(22,'psoft','esharp21','kenpali'),(22,'dive','flippoc21','englyra'),(22,'lea','threi21','sundayiaw'),(22,'gad','whap21','cixac'),(22,'rumo','fdf21','liss')]
class Frame(str):pass
def var(i):
 # Compact seven-letter counter names leave most host substitution keys unused.
 name=''
 while True:
  name+=chr(65+i%7)
  i//=7
  if not i:return name
def inc(i):
 options=[]
 for n in range(1,16):
  if n*n>255:break
  d=i-n*n
  options.append(('{i}'+'i'*(n-10) if n>=10 else 'i'*n)+'s'+ ('i' if d>0 else 'd')*abs(d))
 return min(options,key=len)
def word(k,i):
 if k=='esharp21':
  candidates=['EE '+'E'*i+'\n'] if i else ['###\n']
  for a in range(2,17):
   b,r=divmod(i,a)
   if not b:continue
   t='EE '+'E'*a+'\nEE '+'E'*b+'\nEEEEE#\n'
   if r:t+='EE '+'E'*r+'\nEEEE#\n'
   candidates.append(t)
  return min(candidates,key=len)+'EE#\n'
 if k=='threi21':return ''.join('hoe' if j=='1' else 'o' for j in f'{i:08b}')
 if k=='flippoc21':return ''.join('*.*' if j=='1' else '.' for j in f'{i:08b}')
 if k=='whap21':return 'whup '+var(i)+'\n'
 if k=='fdf21':
  n=inc(i)
  return n+'C'
 raise ValueError(k)
def table(d,k):return d.translate({ord(c):word(k,ord(c)) for c in set(d)})
def source(k,s):
 x=s.encode().decode('latin1')
 a=''
 if k=='whap21':a=''.join('whp '+var(i)+'\n'+('whap '+var(i)+'\n')*i for i in sorted(set(map(ord,x+abc))))
 b='h\n' if k=='fdf21' else '\n'
 if k=='fdf21':a=''.join(('i' if j else '')+'fc'+'{d}'*(j//10)+'d'*(j%10)+'f' for j in range(256))+'{d}'*25+'ddddd'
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
 q="'" if h in ('dive','psoft') else chr(96)
 def lit(s):return q+(s.replace(chr(10),r'\n') if q!=chr(96) else s)+q
 if h=="gad":
  return 'x:='+lit(data)+';'+''.join('x=(/'+a+'/).replace(x,'+lit(b)+');' for a,b in rules)+'println(x)\n'
 e="x[i:j]" if h=="rumo" else lit(data)
 for a,b in rules:
  x,y=lit(a),lit(b)
  if h=='psoft':e='join_words(split_words('+e+','+x+'),'+y+')'
  if h=='dive':e+='.replace('+x+','+y+')'
  if h=='lea':e='replace('+e+','+x+','+y+')'
  if h=='rumo':e='import(`text`).replace('+e+','+x+','+y+',-1)'
 if h=='rumo':
  guard=' || '.join('x[j-1:j]=='+lit(c) for c in '!%:|;?/')
  return 'x:='+lit(data)+';i:=0;for i<len(x){j:=i+8192;if j>len(x){j=len(x)};if '+guard+'{j--};import(`fmt`).print('+e+');i=j};import(`fmt`).println(``)\n'
 return dict(psoft='say '+e,lea='print('+e+')',dive='print('+e+')')[h]+'\n'
specs={
'esharp21':('E♯',140177,'Queue arithmetic, reversal and ASCII output',[('EE EEE\nEE EEEE\nEEEEE#\nEEEE','12'),('EE EEEEEEEEEEEEEEEEEEEEEEE\nEE EEE\nEEEEE#\nEE#','E'),('EE EE\nEE EEEE\nEEE#\nEEEE\nEEEE','42')],'EE#'),
'threi21':('Threi',121913,'Bit tape, AND, invert, loops, MSB-first output',[('ohoeoohoeooo','H'),('oho{e}oooooo','@'),('oh>h&>>>oeoooooo',"@")],'h{e'),
'flippoc21':('Flippocalypse',199599,'Bit tape, conditional restarts and packed binary output',[('.*.*.....*.', 'A'),('.>*.<>.*.....',"\x60"),('.*?...*!....',"p")],'<'),
'whap21':('Whap',135425,'Named counters and indented conditionals with byte output',[('whp x\nwhap x\nwhap x\nwhup x',chr(2)),('whp a\nwhp b\nwhap b\nwhyp a b\n  whap a\nwhup a',chr(1)),('whp a\nwhip a a\n  whap a\n  whap a\nwhop a\nwhop a\nwhup a',chr(0))],'whup x'),
'fdf21':('Functional deadfish~',96338,'Accumulator with square, repeat, functions and calls',[('{i}sdddfcicicddfCCCCC','abc'*5),('iiisoddo','97'),('(i)ii(d)o','1')],'C')}
labels={k:[n,d+' subset / C WASI'] for k,(n,r,d,t,b) in specs.items()}
def register(reg):
 from urllib.parse import quote
 for k,(n,r,d,t,b) in specs.items():
  reg(k,'sun56021a',[k],t,'esolangs.org/w/index.php?title='+quote(n.replace(' ','_'))+'&oldid='+str(r))
