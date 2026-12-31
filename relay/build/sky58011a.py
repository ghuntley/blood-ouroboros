import json,string
from functools import partial
from collections import Counter
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
plans=[('sesan','minsky11','gdscript'),('rexlang','caps11','anikode'),('kyroscript','cells11','moedertaal'),('once','spoiler11','vylang'),('fernlang','rats11','kocha')]
class Link(str):pass
def slope(n,reg=1):return (('+' if n>=0 else '-')*reg+' ')*abs(n)
def rat(n):return ('+\n' if n>=0 else '-\n')*abs(n)
def word(k,i):
 if k=='caps11':return 'IO_PUSH &'+str(i)+' &0 STOP '
 if k=='cells11':return f'Set current cell to {i}\nSay current cell\n'
 if k=='spoiler11':return chr(i)+'^"'
 if k=='minsky11':
  r=2 if i>=80 else 1
  n=i-(98 if r==2 else 53)
  return slope(n,r)+'>'*r+' '+slope(-n,r)
 if k=='rats11':return '}\n'+rat(i-57)+'*\n{\n'
 raise ValueError(k)
def table(d,k):
 words={ord(c):word(k,ord(c)) for c in set(d)}
 if k=='rats11':return d[::-1].translate({n:v[::-1][1:]+'\n' for n,v in words.items()})
 return d.translate(words)
def source(k,s):
 assert s.isascii()
 if k=='caps11':
  a='BUILD BLOCK 1 STOP '
  for i in range(1,127):
   j=i
   if j<32:
    j=10 if j>=10 else 1
    if j==1:a+='ENTRY ~ STOP '+f'INCREMENT &{i-1} STOP '*(1+i);continue
    c='%n'
   else:
    while chr(j) not in string.ascii_letters+' !()*+,-./:;<=>?@[]^_':j-=1
    c='%s' if j==32 else chr(j)
   a+='ENTRY '+c+' STOP '+f'INCREMENT &{i-1} STOP '*(i-j)
  assert all(0<ord(x)<127 for x in s)
  a+=''.join(f'LOAD &{i} STOP ' for i in range(126))+'BUILD BLOCK 5 STOP BUILD IO STOP CONNECT &0 /dev/stdout STOP UNLOAD +A STOP '
  b='\n'
 elif k=='spoiler11':a,b='∅','∅\n'
 elif k=='cells11':a,b='','Stop\n'
 elif k=='minsky11':a,b=slope(53)+slope(98,2),'\n'
 elif k=='rats11':
  def deltas(t):
   cur=57
   for c in t:
    yield chr(640+ord(c)-cur);cur=ord(c)
   yield chr(896+57-cur)
  lhs,rhs=s.split(D)
  s=''.join(deltas(lhs))+D+''.join(deltas(rhs))
  a='_\n';b='+\n'*48+'9\n~\n'
 words={}
 for c in set(s.replace(D,''))|set(alpha):
  v=ord(c)
  words[c]=word(k,v) if k!='rats11' or c in alpha else rat(v-640)+'*\n' if v<768 else rat(v-896)
 if k=='rats11':
  parts=s.split(D)
  def flip(t):return t[::-1][1:]+'\n'
  words={x:flip(y) if y else '' for x,y in words.items()}
  s=parts[1][::-1]+D+parts[0][::-1]
 p=Link(a+D.join(t.translate(str.maketrans(words)) for t in s.split(D))+b)
 p.raw=s;p.words=words;p.a=a;p.b=b
 return p
def encode(k,p):
 words=p.words
 freq=Counter(p.raw.replace(D,''))
 for c in alpha:freq[c]+=180000
 tags={x:x for x in alpha}
 # Intermediate labels isolate command symbols from the source alphabet.
 spare=[x for x in string.ascii_letters if x not in alpha+'YZ']
 it=iter(spare+['Y'+x for x in spare]+['Z'+x for x in spare]+['YY'+x+y for x in spare for y in spare])
 for x,_ in freq.most_common():
  if x not in tags:tags[x]=next(it)
 text=D.join(t.translate(str.maketrans(tags)) for t in p.raw.split(D))
 delayed={}
 if k in ('caps11','cells11'):
  patterns=['IO_PUSH &',' &0 STOP '] if k=='caps11' else ['Set current cell to ','\nSay current cell\n']
  delayed=dict(zip(patterns+list(string.digits),'!?%&*+=:;<>/'))
 if k=='rats11':delayed={'+\n'*32:'!', '-\n'*32:'?','+\n'*8:'%', '-\n'*8:'&'}
 if k=='spoiler11':
  remap={'"':'⟦','^':'⟧'}
  return p.raw.translate(str.maketrans(remap)),[(remap.get(c,c),words[c]) for c in sorted(freq,key=freq.get)]
 def sub(t):
  for x,y in delayed.items():t=t.replace(x,y)
  return t
 steps=[(tags[x],sub(words[x])) for x in sorted(freq,key=lambda x:(-len(tags[x]),freq[x]))]
 steps+=[(y,x) for x,y in reversed(delayed.items())]
 return text,steps
def emit(h,k,p):
 text,steps=encode(k,p)
 q=lambda s:json.dumps(s,ensure_ascii=False)
 if h=='rexlang':
  return 'x = '+q(text)+'\n'+''.join('x = x.replaceAll('+q(x)+','+q(y)+')\n' for x,y in steps)+'p {'+q(p.a)+' + x}\n'
 start=q(text)
 if k=='rats11':
  l,r=text.split(D)
  start=q(l)+' + reverse("'+D+'") + '+q(r)
  return 'let x = '+start+'\n'+''.join('x = replace(x,'+q(a)+','+q(b)+')\n' for a,b in steps)+'print('+q(p.a)+' + x + '+q(p.b[:-1])+')\n'
 func='__builtin_replace' if h=='sesan' else 'replace'
 body=(func+'(')*len(steps)+start+''.join(','+q(a)+','+q(b)+')' for a,b in steps)
 if p.a:body=q(p.a)+' + '+body
 if p.b!='\n':body+=' + '+q(p.b[:-1])
 if h=='sesan':return '__builtin_print(['+body+'],"\\n");\n'
 if h=='once':return 'say '+body+'\n'
 return 'print('+body+')\n'
wrap={k:partial(source,k) for h,k,t in plans}
hosts={h:partial(emit,h,k) for h,k,t in plans}
def wiki(title,rev):return 'esolangs.org/w/index.php?title='+title+'&oldid='+str(rev)
def column(t):return '\n'.join(t[::-1])+'\n'
def display(pre,body):
 return 'BUILD BLOCK 1 STOP '+pre+' BUILD BLOCK 5 STOP BUILD IO STOP CONNECT &0 /dev/stdout STOP '+body
specs={
'minsky11':('Minskyfuck','Paired counter tokens, guarded decrements, conditional branch and byte output',wiki('Minskyfuck',197869),[
 ('+ '*65+'>','A'),
 ('++ '*66+'>> -- >>','BA'),
 ('+ '*68+'- ? + + : >','C'),
 ('- '*4+'+ '*33+'>','!')],'<'),
'cells11':('.д.','Integer cells, pointer, stack, multiplication and ASCII or number output',wiki('.%D0%B4.',206447),[
 ('Set current cell to 7\nMul current cell by 6\nOutput number','42'),
 ('Go right\nAdd 16 to current cell\nGo left\nAdd right\nDouble current cell\nSay current cell',' '),
 ('Set current cell to 9\nSquare current cell\nPush current cell\nReset current cell\nPop to current cell\nSub 16 from current cell\nSay current cell','A')],'Pop to current cell'),
'spoiler11':('Spoiler:','Stacked characters and integers, conversion, arithmetic and stack reversal',wiki('Spoiler:',189166),[
 ('∅6^ī7^ī*"∅','42'),('∅X^Y^#"∅','X'),('∅9^ī3^ī/4^ī+"∅','7'),('∅!^"^^"∅','!^')],'∅+∅'),
'caps11':('Caps','Character blocks, cross-block memory, increment and stdout stream operations',wiki('Caps',161494),[
 (display('ENTRY A STOP INCREMENT &0 STOP LOAD &0 STOP','UNLOAD STOP IO_PUSH &1 &0 STOP'),'B'),
 (display('ENTRY X STOP ENTRY Y STOP LOAD &0 STOP LOAD &1 STOP','UNLOAD STOP UNLOAD STOP IO_PUSH &1 &0 STOP IO_PUSH &2 &0 STOP'),'YX'),
 (display('ENTRY z STOP ENTRY %n STOP LOAD &0 STOP LOAD &1 STOP','UNLOAD +A STOP INCREMENT &1 STOP IO_PUSH &1 &0 STOP IO_PUSH &2 &0 STOP'),'{\n')],'BUILD BLOCK 1 STOP LOAD &0 STOP'),
'rats11':('Ratsize','Bottom-up single-column queue grid with duplication, dequeue, arithmetic and output',wiki('Ratsize',94165),[
 (column('~5}++!{!_'),'75'),(column('~8~2-{--!_'),'0'),(column('~9'+'+'*56+'*+*_'),'AB'),(column('~2----!_'),'-2')],column('{_'))}
labels={k:[name,desc+' / WASI SDK 35'] for k,(name,desc,*_) in specs.items()}
def register(reg):
 for k,(_,_,ref,tests,_) in specs.items():reg(k,'sky58011a',[k],tests,ref)
