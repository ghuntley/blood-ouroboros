I=chr(1)
def ap(x,*ys):
 for y in ys:x=(x,y)
 return x
def contains(t,a):return a==t or isinstance(t,tuple) and any(contains(i,a) for i in t)
def abstract(a,t):
 if a==t:return I
 if not contains(t,a):return ap('K',t)
 x,y=t
 if not contains(x,a):return x if a==y else ap('B',x,abstract(a,y))
 return ap('S',abstract(a,x),abstract(a,y))
def fun(seq,x):
 for a in seq[::-1]:x=abstract(a,x)
 return x
def numeral(y):
 while True:
  n=len(y)-1
  if n<=127 and chr(n) not in "BSK":return chr(n),y
  if n>127:
   for a in range(2,64):
    if n%a==0 and n//a<=127 and chr(n//a) not in "BSK":return "B"+chr(a)+chr(n//a),y
  y=I+y
def join(x,y):
 if len(y)==1:return x+y
 m,y=numeral(y)
 if len(x)==1:return m+'B'+x+y
 n,x=numeral(x)
 return join(join("S",n),m)+'B'+x+y
def encode(t):
 return t if isinstance(t,str) else join(*map(encode,t))
Q=fun('pxo',ap('p','o',ap('o','x')))
T=fun('rpx',ap('r',ap(Q,'p','x')))
G=fun('fpn',ap('n',T,ap('f','f'),'p'))
H=ap('K',ap('K','K'))
F=fun('fpa',ap('a',G,H,'f','p'))
initial=ap('S',I,I,F,ap('K',I))
R=fun('rpx',ap('x',I,'K','K',I,ap('r','r',ap(Q,'p','x')),ap(F,F,'p')))
H2=ap('K',ap('K',ap(R,R)))
F2=fun('fpa',ap('a',G,H2,'f','p'))
initial2=ap('S',I,I,F2,ap('K',I))
import re
D='__INSERT_TABLE__'
def table(s):return ''.join('K'+chr(len(s[i:i+64]))+s[i:i+64] for i in range(0,len(s),64))
def bes(s):
 assert s and not s.endswith(D)
 if D in s:
  a,b=s.split(D)
  assert a and b
  return encode(initial2)+table(a[:-1])+'B'+I+a[-1]+D+'K'+table(b[:-1])+'B'+I+b[-1]
 return encode(initial)+table(s[:-1])+'B'+I+s[-1]
def ce(code):return "var Emit : module\ninclude '%IO1'\nprocess Send\nimports(var IO)\nbegin\n"+code+"\nend Send\nend module"
def eu(s):
 body=s.replace('$','$$').replace("'","$'").replace('\n','$N').replace('\t','$T')
 return ce("IO.PutStr('"+body+"$E')")
def ms(c):return 'BEGIN "emit"\nINITIAL PROCEDURE;\nBEGIN\n'+c+'\nEND;\nEND "emit"'
def sail(s):return ms('\n'.join('write(logFile,"'+p.replace('"','""')+'");' for p in s.split('\n')[:1])+''.join('\nwrite(logFile,eol);\nwrite(logFile,"'+p.replace('"','""')+'");' for p in s.split('\n')[1:]))
def am(t):return 'module emit.\nuse string; streamio.\nrules.\nend emit.\n?- '+t+'.'
def alf(s):
 return am(', '.join(('put('+str(ord(x))+')') if x in ['"',chr(10),chr(9)] else 'write_string("'+x+'")' for x in re.split(r'(["\n\t])',s) if x))
wrap={'beskew10':bes,'ceuc10':eu,'mainsail10':sail,'alf10':alf}
labels={};refs={};tests={}
def add(k,n,d,r,*cases):
 labels[k]=[n,d+' subset / CPython WASI'];refs[k]=r;tests[k]=list(cases)
add('beskew10','Beskew','lazy B/S/K reductions and Church numeral iteration','esolangs.org/w/index.php?title=Beskew&oldid=95613',
 ('\7BKS\1\1BS\1KX','X'),('\2K\1jj'+bes('B'),'B'),('SKK'+bes('K'),'K'),(bes('BSK'),'BSK'),(bes('abc'*23),'abc'*23))
add('ceuc10','Concurrent Euclid','IO1 and process scheduling','facultyweb.cs.wwu.edu/~clausoa/euclid.pdf',
 (ce("IO.PutStr('Hi$Sthere$N$E')"),'Hi there\n'),
 (ce("for i in 1 .. 4\nIO.PutStr('+$E')\nend for"),'++++'),
 (ce("IO.PutStr('A$E')\nIO.PutStr('C$E')\nend Send\nprocess More\nimports(var IO)\nbegin\nIO.PutStr('B$E')").replace("end Send\nend module","end More\nend module"),"ABC"))
add('mainsail10','MAINSAIL','integer assignments, counted loops and log output','bitsavers.trailing-edge.com/pdf/xidak/mainsail_v12/Mainsail_Tutorial_Volume_1_Mar89.pdf',
 (ms('INTEGER i;\nFOR i := 1 UPTO 3 DO write(logFile,i);'),'123'),
 (ms('INTEGER n;\nn := 7*8;\nwrite(logFile,n);'),'56'),
 (ms('write(logFile,"One" & " two",eol);'),'One two\n'))
add('alf10','Algebraic Logic Functional programming language','string terms, unification and streamio','www.michaelhanus.de/systems/ALF/manual.pdf',
 (am('write_string(conc_string("a","b"))'),'ab'),
 (am('string_nat(S,37), write_string(S), nl'),'37\n'),(am('put(65), put(66)'),'AB'))
negative=''
def register(reg):
 for n in wrap:reg(n,'python',['-B','/tools/sun56010a/run.py',n],tests[n],refs[n])
