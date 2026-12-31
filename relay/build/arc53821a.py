# SPDX-License-Identifier: 0BSD
import json
from functools import partial
from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
plans=[(14,'llml','bur21','laadle'),(22,'nxl','flip21','checklang'),(22,'craftlang','travel21','clou'),(22,'golem','gopher21','noolang'),(22,'luma','bosol21','omlang'),(12,'velice','manhattan21','zerozero')]
class Frame(str):pass
def move(i):
 # Gopher single-step deltas. Use the ASCII subset of the instruction set.
 a,b=(':$&?^+', ';#%!@-') if i>=0 else (';#%!@-',':$&?^+')
 s='';i=abs(i)
 for c,v in zip(a,[128,64,32,16,8,1]):
  n,i=divmod(i,v);s+=c*n
 return s.replace('$','&&').replace('^','++++++++').replace('@','--------')
def bosol(i):
 options=[]
 for base,key in [(4,'X'),(16,'Y'),(64,'R'),(0,None)]:
  buf='=A'+key+'=\n' if key else '-AA-\n'
  delta=i-base
  for amount,r in [(64,'R'),(16,'Y'),(4,'X'),(1,'+')]:
   count=round(delta/amount)
   op='+' if count>=0 else '-'
   buf+=(op+'A'+(r if amount>1 else op)+op+'\n')*abs(count)
   delta-=count*amount
  options.append(buf)
 return min(options,key=len)+'ascA\n'
def word(k,i):
 if k=='bur21':return '#'+str(i)+'!!.'
 if k=='manhattan21':
  a,b=divmod(i,9)
  return (str(a) if a<10 else str(a//9)+'9*'+str(a%9)+'+')+'9*'+str(b)+'+ap'
 if k=='flip21':return 'OTPT '+str(i*8)+'\n'
 if k=='travel21':return 'SET A '+str(i)+'\nCAT A NOW 1\n'
 if k=='bosol21':return bosol(i)
 if k=='gopher21':
  literal=json.dumps(chr(i))[1:-1]
  return ''.join(move(ord(c))+'<'+move(-ord(c)) for c in literal)
 raise ValueError(k)
def ends(k):
 if k=='flip21':return ''.join('FLIP '+str(i)+'\n' for i in range(2048) if (i//8) & (128>>(i%8))),'#END\n'
 if k=='bosol21':return '+A++\n+A++\n*AA*\n=XA=\n*AA*\n=YA=\n*AX*\n=RA=\n','#END\n'
 if k=='gopher21':return move(34)+'<'+move(-34),move(34)+'<=\n'
 return {'bur21':('~@,',';\n'),'travel21':('','SET F 0\n'),'manhattan21':('>','#\n')}[k]
def table(d,k):
 return d.translate({ord(c):word(k,ord(c)) for c in set(d)})
def source(k,s):
 if k=='gopher21':assert s.isascii()
 x=s.encode().decode('latin1')
 a,b=ends(k)
 t=Frame(a+D.join(table(y,k) for y in x.split(D))+b)
 t.raw=x;t.a=a;t.b=b
 return t
def emit(h,k,t):
 chars=Counter(t.raw.replace(D,'')+abc)
 alphabet=set(''.join(word(k,ord(c)) for c in chars))
 avail='hijklmnopqrstuvxyzBCDEFGHIJKLMNOPQRSTUVWY_'
 pool=[c for c in avail if c not in alphabet and (h!='llml' or c!='q')]
 codes=iter(head+c for head in ('','~','!','%',':','_','|',';','?','/','@') if head not in alphabet and head not in pool and (h!='llml' or head not in '?/') for c in pool)
 alias={c:c for c in abc if c not in alphabet}
 for c in sorted(chars,key=lambda c:(-chars[c],c)):
  if c not in alias:alias[c]=next(codes)
 data=D.join(x.translate(str.maketrans(alias)) for x in t.raw.split(D))
 rules=[(c,alias[c]) for c in abc if c in alphabet]
 rules.extend((x,word(k,ord(c))) for c,x in sorted(alias.items(),key=lambda kv:(-len(kv[1]),chars[kv[0]])))
 assert 'g' not in alphabet and 'w' not in alphabet and 'w' not in t.a
 return host(h,'g'+data+'w',rules+[('g',t.a),('w',t.b[:-1])])
wrap={k:partial(source,k) for i,h,k,t in plans}
hosts={h:partial(emit,h,k) for i,h,k,t in plans}
def host(h,data,rules):
 q='"' if h=='llml' else "'"
 def lit(s):return q+s.replace('\\','\\\\').replace(q,'\\'+q).replace('\n',r'\n')+q
 expr=lit(data)
 if h=='nxl':
  for a,b in rules:expr='replace('+expr+','+lit(a)+','+lit(b.replace(chr(10),'?'))+')'
  return "print(replace("+expr+",'?',from_char_code(10)))\n"
 if h=='velice':
  def lit(s):return "chr("+str(ord(s))+")" if len(s)==1 else chr(39)+s+chr(39)
  return 'var\tx='+expr+'\t'+''.join('x=replace(x,'+lit(a)+','+lit(b)+')\t' for a,b in rules)+'print(x)\n'
 for a,b in rules:
  x=lit(a);y=lit(b)
  if h=='llml':
   def letters(t):return ' plus '.join('char('+str(ord(c))+')' for c in t) if t else lit(t)
   x,y=letters(a),letters(b)
  if h in ['llml','luma']:expr='replace('+expr+','+x+','+y+')'
  if h in ['golem','craftlang']:expr+='.replace('+x+','+y+')'
 if h=='llml':return 'say '+expr+'\n'
 if h=='golem':return 'println('+expr+')\t\n'
 if h=='craftlang':return 'println('+expr+')\n'
 return 'print('+expr+')\n'
specs={
 'bur21':('Bur',61463,'Numeric stack, division, variables and ASCII output',[('~@,#16!#8!`?!;','2'),('~@,#65!!.;','A'),('~@,#42!~$x?~$x!!v;','42\n')],'~@,!;'),
 'flip21':('Bitflipper',172259,'Bit memory, jumps, tests and byte printing',[('FLIP 1\nFLIP 7\nOTPT 0\n','A'),('FLIP 1\nSKIP 1\nFLIP 7\nOTPT 0','@'),('FLIP 1\nJUMP 3\nFLIP 7\nFLIP 6\nOTPT 0','B')],'FLIP -12'),
 'travel21':('TRAVEL 33',57364,'Forward execution with six registers, GOTO, present CAT',[('SET B 63\nADD B 5\nCAT B NOW 1','A'),("SET C 'D'\nSUBTRACT C 5\nCAT C NOW 1",'B'),('SET A 67\nGOTO 4\nSET A 0\nCAT A NOW 1','C')],'SET Z 42'),
 'manhattan21':('Manhattan',207412,'Rectangular grid, stack arithmetic, mirrors and ASCII',[('>67*o#','42'),('>88*1+a#','A'),('>5c*o#','25')],'>p#'),
 'gopher21':('Gopher',120984,'Pointer arithmetic, character buffer and literal expression',[(move(34)+'<'+move(31)+'<'+move(-31)+'<=','A'),('&++<\'--<%<=','B'),(move(68)+'.<'+move(33)+'<'+move(-33)+'<=','C')],'+<='),
 'bosol21':('Bosol',179791,'Registers, arithmetic, stack and ASCII output',[('+A++\n+A++\n*AA*\n*AA*\n*AP*\n+A++\nascA','A'),('+A++\n+A++\n=XA=\nPXD\n+AD+\nprtA','4'),('+A++\n=RA=\n+AR+\n-AR-\nprtA','1')],'prtD')}
labels={k:[n,d+' subset / C WASI'] for k,(n,r,d,t,b) in specs.items()}
def register(reg):
 for k,(n,r,d,t,b) in specs.items():
  reg(k,'arc53821a',[k],t,'esolangs.org/w/index.php?title='+n.replace(' ','_')+'&oldid='+str(r))
