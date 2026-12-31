import collections,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def table(d,k):return encode(d) if k in wrap else d
def compress(t,unsafe):
 raw=t.source
 chars=list(A)+[c for c,_ in collections.Counter(raw.replace(D,'')).most_common() if c not in A]
 keys='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNPRSTUVWYZ'
 enc={c:c for c in A if c not in unsafe}
 for i,c in enumerate(x for x in chars if x not in enc):
  enc[c]=keys[i] if i<len(keys) else 'Q'+keys[i//len(keys)]+keys[i%len(keys)]
 text=D.join(x.translate(str.maketrans(enc)) for x in raw.split(D))
 rules=[(c,enc[c]) for c in A if c in unsafe]
 rules+=[(enc[c],encode(c)) for c in sorted(chars,key=lambda c:(-len(enc[c]),c in A))]
 return text,rules
ops=['@%03dO'%n for n in range(256)]
def encode(s):return ''.join(ops[i] for i in s.encode())
def emit(s):
 t=Program(D.join(encode(x) for x in s.split(D))+'\n\n>>>>');t.source=s;return t
def bridge(s):
 raw,rules=compress(s,'0123456789')
 q=lambda v:'"'+v+'"'
 import re
 a,b=raw.split(D)
 patterns=collections.Counter(re.findall('.{10}',a+b))
 first=[]
 for token,(word,n) in zip('!$%&()*+,-./:;<=>?@[]^|~',patterns.most_common()):
  if n<10:break
  if word not in a and word not in b:continue
  a=a.replace(word,token);b=b.replace(word,token)
  first.append((token,word))
 rules=first+rules
 t=q(a+D+b)
 for a,b in rules:t='__builtin_replace('+t+','+q(a)+','+q(b)+')'
 return t+'+"\n\n>>>>";\n'
wrap={'marblemaze06':emit}
labels={'marblemaze06':['Marble maze','Synchronous moving marbles, decimal accumulation, deque and arithmetic board cells / QuickJS']}
def register(reg):
 reg('marblemaze06','qjs',['--std','--script','/tools/sky58006e.js'],[
 ('@065O@066O\n\n>>>>','AB'),('@12-Q\n\n>>>>','-12'),
 ('@6Q@10Q\n\n>>>','610'),('@#\n7Q\n\nv>','7'),
 ],'esolangs.org/wiki/Marble_maze')
bad={'marblemaze06':['@0O','@$\n\n>','@}Q\n\n>>']}
