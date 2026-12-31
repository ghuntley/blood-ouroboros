from collections import Counter
import json,sun56017a
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def route():
 out=[a+b+c for a in ('','R2 ','L2 ','R2 R2 ') for b in ('','L ','R ') for c in ('','U ','D ') if a+b+c]
 return sorted(out[:17],key=len)+sorted(out[17:],key=len)
def back(x):return ''.join({'R2':'L2','L2':'R2','U':'D','D':'U','L':'R','R':'L'}[a]+' ' for a in reversed(x.split()))
def load(n):
 if n==0:return ''
 if n>=34:
  if n%2:return load(n-17)+'U’ '
  return load(n//2)+'L’ '
 if n%2 and n>17:return 'U’ U’ U’ '+'D’ '*((51-n)//2)
 return 'U’ '*(1 if n%2 else 2)+'D’ '*(((17 if n%2 else 34)-n)//2)
def reset(n):
 if n<35:return ('U’ ' if n%2 else '')+'D’ '*((n+(17 if n%2 else 0))//2)
 if n%2:return 'U’ '+reset(n+17)
 return 'R’ '+reset(n//2)
def emit(x):return x+'B '+back(x)
def table(s):return s.translate({ord(c):emit(x) for c,x in zip(A,route())})
def make(s):
 chars=A+''.join(c for c,_ in Counter(s.replace(D,'')).most_common() if c not in A)
 pos=dict(zip(chars,route()))
 pre=''.join(x+load(ord(c))+back(x) for c,x in pos.items())
 codes={c:emit(pos[c]) if c in pos else load(ord(c))+'B '+reset(ord(c)) for c in chars}
 y=Program(pre+D.join(t.translate(str.maketrans(codes)) for t in s.split(D))+'\n')
 y.raw=s;y.codes=codes;y.pre=pre
 return y
def nox(y):
 body,pairs=sun56017a.compress(y.raw,y.codes.__getitem__)
 rules=[]
 original=body
 for width in (512,128,64,32,16,8):
  for phrase,n in Counter(body[i:i+width] for i in range(0,len(body),width)).most_common(20):
   if n<12 or '__' in phrase or '~' in phrase or phrase not in body:continue
   key='~'+str(len(rules))+'~'
   body=body.replace(phrase,key)
   rules.append((key,phrase))
 assert __import__('functools').reduce(lambda t,p:t.replace(*p),rules,body)==original
 pairs=rules+pairs
 quote=lambda s:json.dumps(s,ensure_ascii=False)
 return 'connect string\nmsg = '+quote(body)+'\n'+''.join('msg = string.replace(msg,'+quote(a)+','+quote(b)+')\n' for a,b in pairs)+'display('+quote(y.pre)+' + msg)\n'
wrap={'cube28':make}
labels={'cube28':['F²','Cube storage, arithmetic, navigation and character output / C WASI']}
bad={'cube28':'F2'}
nox_launcher="import sys;sys.path.insert(0,sys.argv[1]);from nox.lexer import Lexer;from nox.parser import Parser;from nox.interpreter import Interpreter;m=Interpreter();from nox.interpreter import _module;m.env.set('string',_module('string',{'replace':lambda s,a,b:s.replace(a,b)}));m.run(Parser(Lexer(sys.stdin.read()).tokenize()).parse())"
def register(reg):
 import pymmp43
 def host(k,v,args,t,r):
  reg(k,v,['-B','-c',nox_launcher,'/tools/sky58028e'],t+[('connect string\ndisplay(string.replace("goo","o","b"))\n','gbb\n')],r)
 pymmp43.register(host)
 reg('cube28','sky58028e',[],[('U’ L’ B2','34'),('U’ U’ L’ D’ B','B'),('L2 U’ R2 U’ D’ B2 L2 B2','1517'),('U’ L L L L’ R’ B2','17')],'esolangs.org/w/index.php?title=F%C2%B2&oldid=85903')
