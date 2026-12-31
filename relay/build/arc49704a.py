import json,base64
from spire48626a import hexwords,vcl
ABC='0123456789abcdefX'
from spire48604a import D
from teamrustl import node,graph
def bytecodes(s):
 assert s.isascii()
 return s.translate({i:str(i)+"," for i in range(128)})
def b64(s):return base64.b64encode(s.encode()).decode()
def outs(s):return ''.join('out '+str(ord(c))+'\n' for c in s)
def enc(d,k):
 if k=='stopwatch04':return d.translate({i:outs(node(chr(i))) for i in range(128)})
 if k=='returnzero':return bytecodes(d)
 if k=='functionable':return bytecodes(d)
 if k=='ifyf04':return b64(hexwords(d))
 if k=='help04':return hexwords(b64(hexwords(d)))
 return d
def varnish(s):
 from collections import Counter
 import string
 a,b=s.split(D)
 # Each Marbelous cell occupies three bytes, exactly one base64 quantum.
 def recover(x):
  raw=bytes.fromhex(x)
  return bytes.fromhex(base64.b64decode(raw).decode()).decode('ascii')
 left=recover(a.removeprefix('out '+hexwords('fuck "')))
 right=recover(b.removesuffix(hexwords('"')))
 def rep(d,x,y):return 'regsuball('+d+',"'+x+'","'+y+'")'
 def lit(t):
  # Frequent bytes have single-character codes. Rare bytes use two-character tags.
  freq=Counter(t)
  chars=string.ascii_lowercase+string.ascii_uppercase[6:-1]
  codes=list(chars)+['~'+c for c in chars]+['@'+c for c in chars]
  tags=dict(zip([c for c,n in freq.most_common()],codes))
  assert len(tags)==len(freq)
  d='"'+t.translate(str.maketrans(tags))+'"'
  for c in reversed(tags):d=rep(d,tags[c],enc(c,'help04'))
  return d
 d='"'+D+'"'
 for a,b in zip(ABC,'ghijklmnopqrstuvw'):d=rep(d,a,b)
 for a,b in zip(ABC,'ghijklmnopqrstuvw'):d=rep(d,b,enc(a,'help04'))
 return vcl('"out '+hexwords('fuck "')+'" + '+lit(left)+' + '+d+' + '+lit(right)+' + "'+hexwords('"')+'"')
def ifyf(s):
 a,b=s.split(D)
 assert len(a)%3==0
 return 'fuck "'+b64(a)+D+b64(b)+'"'
class F(str):pass
def func(s):
 a,b=s.split(D)
 assert b
 z=F('output(list('+bytecodes(a)+D+bytecodes(b)[:-1]+'),1)');z.input=s;return z
def rz(s):
 assert '"' not in s
 z=F('write("'+s+'")');z.input=s.input;return z
def srl(s):
 import re
 t=s.input
 assert t.isascii() and t.endswith(chr(10))
 t=t[:-1]
 tokens={c:'~'+chr(65+i) for i,c in enumerate(['~',chr(10),chr(34),chr(92),' ',','])}
 t=t.translate({ord(c):v for c,v in tokens.items()})
 # Turn digits into tags before introducing numeric output.
 lines=['.* _ io write("output(list(','.* _ r '+t]
 for i in range(10):lines.append(str(i)+' r r ~'+chr(71+i))
 for i in range(10):lines.append('~'+chr(71+i)+' r r '+str(i+48)+',')
 for c,v in tokens.items():lines.append(v+' r r '+str(ord(c))+',')
 for c in sorted(set(t.replace(D,'')+ABC)-set('0123456789~')):
  lines.append(re.escape(c)+' r r '+str(ord(c))+',')
 lines+=['^ r io ','.* _ io 10),1)")']
 return chr(10).join(lines)+chr(10)
def watch(s):
 z=F('Main() {\n'+D.join(t.translate({i:outs(chr(i)) for i in range(128)}) for t in s.split(D))+'}\n')
 z.input=s.target
 return z
def jq(s):
 codes=json.dumps([outs(node(chr(i))) for i in range(128)])
 start=json.dumps('Main() {\n'+outs('print("'+graph(0)))
 repeat=json.dumps(outs('b=!b>ab%^az>ba=b'))
 tail=json.dumps(outs('")')+'}\n')
 return codes+' as $t | '+start+'+('+repeat+'*127)+('+json.dumps(s.input)+'|explode|map($t[.])|join(""))+'+tail
wrap={'functionable':func,'guess04':lambda s:'_+«'+s+'»','help04':lambda s:'out '+D.join(map(hexwords,s.split(D))),'ifyf04':ifyf,'stopwatch04':watch,'returnzero':rz}
labels={
 'functionable':['Functionable','Nested arithmetic, variable, conditional and character-list subset'],
 'stopwatch04':['Stopwatch','Sequential virtual clock, stopwatch and function calls'],
 'guess04':['Guess','Inferred integer and string command subset'],
 'help04':['Help.','Hexadecimal byte-cell machine subset with jumps'],
 'ifyf04':['I fuck, you fuck','Case-insensitive arithmetic, counters and encoded literals'],
 'returnzero':['Return()zero','Left-to-right expressions, assignment, short circuit and write']}
revs=[188147,107872,189445,97030,186936,99090]
tests={
 'functionable':[('output(list(65,66),1)','AB'),('let(x,6);output(mul(x,7),0)','42'),("if(eq(2,2),output('Z',1),output(0,0))",'Z')],
 'stopwatch04':[('Main() {\nout 72\nout 105\n}','Hi'),('Main() {\nw = watch\nstart w\nsleep 32\nstop w\nsleep 8\nstart w\nsleep 33\nout time w\n}','A'),('add(a,b) {\nw = watch\nstart w\nsleep a\nsleep b\nreturn stop w\n}\nMain() {\nout add(64,2)\n}','B')],
 'guess04':[('_+«Hello!»','Hello!'),('#1=4 #1+2 _+#1','6'),('#2=65 #2>"1 _+"1','A'),('"1=«abc» !"1 _+"1','cba')],
 'help04':[('out 48 69','Hi'),('set $0 40\nadd $0 2 $0\nout $0','B'),('if_ $3\nout 41\nout 43','C'),('jmp 2\nout 51\nout 52','R')],
 'ifyf04':[('fuck "SGk="','Hi'),("There's a fucker named a\nFuck a 64 times\nI fuck A\na fucks you again.",'A'),("There's a fucker named x\nThere's a fucker named y\nFuck x 6 times\nFuck y 7 times\nx fucks y again\ny fucks you",'42')],
 'returnzero':[('write(2+3*4)','20'),('a="xy7"&write(a[3]+1)','8'),('write(write(2+(3*4)))','1414'),('0&write(2)','')]}
bad=dict(functionable='output(unknown,1)',stopwatch04='Main() {\nMain()\n}',guess04='_+#2',help04='out ZZ',ifyf04='I fuck missing',returnzero='write("x"[0])')
def register(reg):
 for k,rev in zip(labels,revs):
  title=labels[k][0].replace(' ','_')
  reg(k,'python',['-B','/tools/arc49704a.py',k],tests[k],'esolangs.org/w/index.php?title='+title+'&oldid='+str(rev))
