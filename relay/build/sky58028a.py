from collections import Counter
import sun56001c as lamp
import string,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def moves(k):return '>'*k+'<'*(-k)
def emit(s):
 p=0;out=''
 for c in s:
  if c=='\n':out+='N';continue
  n={'0':0,'1':1,'2':-1}[c]
  out+=moves(n-p)+'`'
  p=n
 return out+moves(-p)
def scalar(c):return emit(lamp.scalar(c))
def table(d):return d.translate({ord(c):scalar(c) for c in set(d)})
# 6vvvv... instead initialize 48 = (16-10)*8, right 49, left 50
first='"6v8>6v8^<<6v8^^>'+emit('221\n120\n')
last=emit('000\n')+'\n'
def make(s):
 y=Program(first+D.join(table(t) for t in s.raw.split(D))+last)
 y.raw=s.raw
 return y
def surreal(p):
 def swap(x,c,v):return 'string::replace('+x+','+json.dumps(c)+','+json.dumps(v)+')'
 def fixed(s):
  # Preserve 1-character names for the common symbols. Uncommon ones
  # need two characters and are expanded before shorter names.
  freq=[c for c,_ in Counter(s).most_common()]
  names=string.ascii_letters.replace('N','').replace('Z','')+'3456789'
  keys=dict(zip(freq,list(names)+['~'+c for c in names]))
  assert len(keys)==len(freq)
  text=s.translate(str.maketrans(keys))
  rules=[]
  for width in (32,16,8):
   for phrase,n in Counter(text[i:i+width] for i in range(0,len(text)-width,width)).most_common(8):
    if n<18 or '_' in phrase or 'Z' in phrase or phrase not in text:continue
    key='_'+names[len(rules)]+'Z'
    text=text.replace(phrase,key)
    rules.append((key,phrase))
  x=json.dumps(text)
  assert __import__("functools").reduce(lambda a,r:a.replace(*r),rules,text)==s.translate(str.maketrans(keys))
  for k,v in rules:x=swap(x,k,v)
  for c,k in reversed(keys.items()):x=swap(x,k,scalar(c))
  return x
 a,b=map(fixed,p.raw.split(D))
 x=json.dumps(D)
 for c,t in zip(A,string.ascii_uppercase.replace('N','')):x=swap(x,c,t)
 for c,t in zip(A,string.ascii_uppercase.replace('N','')):x=swap(x,t,scalar(c))
 return 'RETURN string::concat('+json.dumps(first)+','+a+','+x+','+b+','+json.dumps(last)+');\n'
wrap={'ghelpees28':make}
labels={'ghelpees28':['G','Helpeesl straight-line grid and integer tape / C WASI']}
bad={'ghelpees28':'"Q'}
def register(reg):
 reg('ghelpees28','sky58028a',[],[('"682+','A'),('"9^^8vvv`',''),('"6>9<8F^2`','@'),('"3>6>9<?`','\x0f')],'esolangs.org/w/index.php?title=G&oldid=195735')
