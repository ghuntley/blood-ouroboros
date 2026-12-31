# SPDX-License-Identifier: 0BSD
import string
from collections import Counter
windows={2:'astlang skydiv08 ikkljoup',22:'pseudolang skyboink08 ngapak'}
A='0123456789abcdefX'
D='__INSERT_TABLE__'
class P(str):pass
def bits(n):return ''.join('I' if n>>i&1 else 'O' for i in range(7,-1,-1))
B={i:bits(i).replace('I','2:0\n').replace('O','1:0\n') for i in range(256)}
def encode(d,k):
 if k=='skycast08':return dynamic(d)
 if k=='skydiv08':return d
 if k=='skyboink08':return d.translate(B)
 raise KeyError(k)
def div(s):
 assert s.strip()+'\n'==s and s.count('\n')==1
 return '3...3\n'+s[:-1]+'=3\n'
def boink(s):
 s=s.encode().decode('latin1')
 p=P('2:-3\n'+D.join(x.translate(B) for x in s.split(D))+'1:-4\n')
 p.raw=s
 return p
def pseudo(p):
 order=[c for c,n in Counter(p.raw.replace(D,'')).most_common() if c not in A][:21]
 pool=[c for c in string.ascii_letters if c not in 'IO'+A]
 keys=dict(zip(order,pool))
 ids={ord(x):keys.get(x,bits(ord(x))) for x in set(p.raw.replace(D,'')) if x not in A}
 line=D.join(x.translate(ids) for x in p.raw.split(D))
 pairs=[(keys[c],bits(ord(c))) for c in order[::-1]]+[(c,bits(ord(c))) for c in A]+[('O','1:0~'),('I','2:0~'),('!!','2:-3~'),('??','1:-4')]
 expr="'!!"+line+"??'"
 for x,y in pairs:expr="replace("+expr+",'"+x+"','"+y+"')"
 return "print replace("+expr+",'~',chr(10))"
wrap={'skydiv08':div,'skyboink08':boink}
overrides={'pseudolang':pseudo}
spec={'skydiv08':('DIVSPL',186922,'Divisibility rules with inclusive integer ranges and ordered concatenation'),'skyboink08':('Boink',192295,'Bit-addressed conditional branch machine with serial output')}
tests={'skydiv08':[('2...5\nAA=2\nB=3','AA\nB\nAA\n5\n'),('6...6\nFizz=3\nBuzz=2','FizzBuzz\n'),('8...9\nX=Y=4','X=Y\n9\n')],
'skyboink08':[('2:-3\n'+B[65]+'1:-4','A'),('1:3\n1:-4\n2:-3\n'+B[66],'B'),('2:-3\n2:2\n'+B[42]+'1:-4','*')]}
negative={'skydiv08':'2...4\nX=0','skyboink08':'1:bad'}
labels={k:[n,t+' / CPython WASI'] for k,(n,rev,t) in spec.items()}
def register(reg):
 for k,(n,rev,_) in spec.items():
  reg(k,'python',['-B','/tools/sky58008a/run.py',k],tests[k],f'esolangs.org/w/index.php?title={n.replace(" ","_")}&oldid={rev}')
# Cast type signatures and unary constructor streams
import json
def bitsource(n,x):
 return ''.join('IO.'+b+'<' for b in format(n,'08b'))+x+'>'*8
cd=dict(zip(A,string.ascii_uppercase))
def dynamic(d):
 return d.translate({ord(c):x+'<' for c,x in cd.items()})+'Tail<>'+'>'*len(d)
def cast(s):
 before,after=s.split(D);assert s.isascii() and len(after)>1
 others=[c for c,n in Counter(s.replace(D,'')).most_common() if c not in A]
 types=dict(cd)
 types.update((c,'Y'+str(i)) for i,c in enumerate(others))
 def op(seq):return seq.translate({ord(c):name+'<' for c,name in types.items()})
 head='Main<I>\n| IO<_> -> Main<'+op(before)
 post='>'*(len(before)+1)+'\n| Main<v> -> IO<v -> IO.0>\n'
 for c,name in types.items():post+=name+'<I>\n| '+name+'<v> -> '+bitsource(ord(c),'v -> IO.0')+'\n'
 post+='End\n| End<> -> '+bitsource(ord(after[-1]),'IO.null<>')+'\nTail\n| Tail<> -> '+bitsource(ord(after[0]),'Z -> IO.0').replace('Z -> IO.0','')
 start,end=post[:-8],post[-8:]
 body=after[1:-1]
 finish='End<>'+'>'*len(body)+' -> IO.0'+end+'\n'
 p=P(head+D+start+op(body)+finish)
 p.parts=head,start,body,types
 return p
def fazer(p):
 head,start,body,types=p.parts
 q=json.dumps
 # Dictionary keys outside the generated syntax. Reserve ':' for run lengths.
 chars=[c for c,n in Counter(body).most_common()]
 pool=string.ascii_lowercase+'RSTUVWXZ!_^=|?'
 keys=list(pool)+[prefix+x for prefix in '~*' for x in pool]
 tok=dict(zip(chars,keys));assert len(tok)==len(chars)
 raw=body.translate(str.maketrans(tok))
 pairs=[]
 token=tok[chr(92)]
 for i,n in enumerate((16384,4096,1024,256,64,16,4)):
  if token*n in raw or pairs:
   z=':'+str(i)+':';raw=raw.replace(token*n,z)
   pairs.append((z,(':'+str(i+1)+':' if n>4 else token)*4))
 pairs+=[(tok[c],types[c]+'<') for c in reversed(chars)]
 def expand(name,pairs,init):
  flat=','.join(t for pair in pairs for t in pair)
  x='x'+name
  return 'mut '+x+' := str_split('+q(flat)+',",") mut '+name+' := '+init+' '+''.join(f'{name} := str_replace({name},{x}[{i}],{x}[{i+1}]) ' for i in range(0,len(pairs)*2,2))
 def escaped(x):return q(x.replace('-','?K?').replace('\n','?N?'))
 def restore(x):return 'str_replace(str_replace('+x+',"?K?","-"),"?N?",'+q('\n')+') ->> print '
 n=len(body)
 tail=''
 while n:
  tail+=':' +str(n%4)+':';n//=4
 # Form closing constructors by applying a base-four expansion to a string accumulator.
 clos='mut term := "" '
 for c in reversed(tail[1::3]):
  clos+='term := term + term + term + term + "'+('>'*int(c))+'" '
 source='mut tab := "'+D+'" '+expand('op',[(c,cd[c]+'<') for c in A],'tab')+expand('cl',[(c,'>') for c in A],'tab')+expand('line',pairs,q(raw))+clos+restore(escaped(head))+'op ->> print "Tail<>" ->> print cl ->> print '+restore(escaped(start))+'line ->> print "End<>" ->> print term ->> print '+restore(escaped(' -> IO.0>>>>>>>>\n')).strip()+'\n'
 # Share literals so each enclosing language escapes only four quotes.
 import re
 fields=[]
 def literal(match):
  z=json.loads(match[0]);assert '~Q~' not in z
  if z not in fields:fields.append(z)
  return 'bank['+str(fields.index(z))+']'
 source=re.sub(r'"[^"]*"',literal,source)
 return 'mut bank := str_split('+q('~Q~'.join(fields))+',"~Q~") '+source

windows[12]='fazer skycast08 amr'
wrap['skycast08']=cast
overrides['fazer']=fazer
spec['skycast08']=('Cast',113556,'Unary constructor patterns and casts to IO bit lists')
labels['skycast08']=['Cast',spec['skycast08'][2]+' / CPython WASI']
def tiny(s):
 return 'Main<I>\n| IO<_> -> Main<'+'Link<'*(len(s)-1)+'Last<>'+ '>'*len(s)+'\n| Main<v> -> IO<v -> IO.0>\nLink<I>\n| Link<v> -> '+bitsource(ord(s[0]),'v -> IO.0')+'\nLast\n| Last<> -> '+bitsource(ord(s[-1]),'IO.null<>')+'\n'
tests['skycast08']=[(tiny(t),t) for t in ['5','OK','aaa!']]
negative['skycast08']=tiny('h').replace('Last<>','Missing<>',1)
# Exercise ordered pattern selection and a separate closed conversion.
basecase='Main<I>\n| IO<_> -> Main<First<>>\n| Main<v> -> IO<v -> IO.0>\nFirst\n'
tests['skycast08']=[
 (basecase+'| First<> -> IO.0<IO.0<IO.1<IO.0<IO.1<IO.0<IO.1<IO.0<IO.null<>>>>>>>>>\n| First<> -> '+bitsource(70,'IO.null<>'),'*'),
 (basecase+'| First<> -> '+bitsource(79,'Next<> -> IO.0')+'\nNext\n| Next<> -> '+bitsource(75,'IO.null<>'),'OK'),
 (tiny('aaa!'),'aaa!')]
