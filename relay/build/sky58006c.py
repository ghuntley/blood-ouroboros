import collections,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def table(d,k):return encode(d) if k in wrap else d
def compress(t,unsafe):
 raw=t.source
 chars=list(A)+[c for c,_ in collections.Counter(raw.replace(D,'')).most_common() if c not in A]
 keys='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPRSTUVWYZ'
 enc={c:c for c in A if c not in unsafe}
 for i,c in enumerate(x for x in chars if x not in enc):
  enc[c]=keys[i] if i<len(keys) else 'Q'+keys[i//len(keys)]+keys[i%len(keys)]
 text=D.join(x.translate(str.maketrans(enc)) for x in raw.split(D))
 rules=[(c,enc[c]) for c in A if c in unsafe]
 rules+=[(enc[c],encode(c)) for c in sorted(chars,key=lambda c:(-len(enc[c]),c in A))]
 return text,rules
def create():
 words={i:'000'+format(i,'03b') for i in range(8)}
 for j in range(4):
  for a,x in list(words.items()):
   for b,y in list(words.items()):
    for v,op in ((a+b,'011'),(a^b,'100'),(a*b,'110')):
     if v<256 and (v not in words or len(words[v])>len(x)+len(y)+3):words[v]=x+y+op
 return [words[n]+'111' for n in range(256)]
ops=create()
def encode(s):return ''.join(ops[i] for i in s.encode())
def emit(s):
 t=Program(D.join(encode(x) for x in s.split(D))+'\n');t.source=s;return t
def bridge(s):
 raw,rules=compress(s,'01')
 tick=chr(96)
 q=lambda t:tick+t+tick
 t=q(raw)
 for a,b in rules:t='replace('+t+','+q(a)+','+q(b)+')'
 return "print("+t+")"
wrap={'imitate06':emit}
labels={'imitate06':['Imitate','2021 three-bit instructions on an integer stack, addition, multiplication, XOR and character output / QuickJS']}
def register(reg):
 reg('imitate06','qjs',['--std','--script','/tools/sky58006c.js'],[
 ('000110000111110111','*'),('000100000111100111','\3'),('000100000101011111','\t'),(emit('Hi'),'Hi')
 ],'esolangs.org/wiki/Imitate')
bad={'imitate06':['000','010','0','011111']}
