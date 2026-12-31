import string,json
from collections import Counter
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def tern(n):return ''.join(str(n//k%3) for k in (9,3,1))+'\n'
def scalar(c):
 n=ord(c)
 assert n<729
 return tern(2)+tern(n//27)+tern(n%27)
class Program(str):pass
def stage(s):
 p=Program('221\n120\n'+D.join(dyn(t,'lamp501') for t in s.split(D))+'000\n')
 p.raw=s;return p
def dyn(d,k):return d.translate({ord(c):scalar(c) for c in set(d)})
def surreal(p):
 def swap(x,c,v):return 'string::replace('+x+','+json.dumps(c)+','+json.dumps(v)+')'
 def fixed(s):
  # Preserve 1-character names for the common symbols. Uncommon ones
  # need two characters and are expanded before shorter names.
  freq=[c for c,_ in Counter(s).most_common()]
  names=string.ascii_letters.replace('Z','')+'3456789'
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
 for c,t in zip(alpha,string.ascii_uppercase):x=swap(x,c,t)
 for c,t in zip(alpha,string.ascii_uppercase):x=swap(x,t,scalar(c))
 return 'RETURN string::concat("221\\n120\\n",'+a+','+x+','+b+',"000\\n");\n'
wrap={'lamp501':stage}
bridges={'surrealql':surreal}
labels={'lamp501':['Light Pattern','Textual .lpc ternary code lists, scalar calculations and print / WASI C']}
bad={'lamp501':'221\n120\n002\n009\n000\n'}
def register(reg):
 reg('lamp501','sun56001c',[],[('221\n110\n002\n002\n200\n','H'),('221\n101\n001\n002\n020\n022\n101\n001\n010\n','5'),('201\n111\n001\n200\n111\n101\n001\n020\n221\n100\n111\n','6'),(stage('Hello'),'Hello')],'esolangs.org/w/index.php?oldid=135338')
