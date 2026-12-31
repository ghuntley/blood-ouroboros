import collections,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
names='GHIJKLMNOPQRSTUV'
bits=[''.join(b+')' for b in format(n,'04b'))+'\n' for n in range(16)]
def init():
 for j,c in enumerate(names):
  yield '*i\n+i\n',1
  yield '^i;u\n',48
  for value in bits[j][:-1]:
   yield '+'+c+'\n',1
   yield '^'+c+';i\n',ord(value)
   yield '^i;u\n',1
prefix=''.join(t*n for t,n in init())
calls=['<'+k+'\n' for k in names]
def encode(t,v):return ''.join(v[b>>4]+v[b&15] for b in t.encode())
def table(d,k):return encode(d,bits if k=='tempo06' else calls) if k in wrap else d
class Program(str):pass
def body(s,v):return D.join(encode(t,v) for t in s.split(D))
def tempo(s):
 t=Program(body(s,bits));t.source=s;return t
def triska(s):
 t=Program(prefix+body(s.source,calls));t.source=s.source;return t
def bridge(s):
 raw=s.source
 chars=list(A)+[c for c,n in collections.Counter(raw.replace(D,'')).most_common() if c not in A]
 letters='ghijklmnopqrstuvwxyzABCDEFYWZ'
 enc={c:c for c in A}
 for j,c in enumerate(chars[len(A):]):enc[c]=letters[j] if j<len(letters) else '~'+letters[j//len(letters)]+letters[j%len(letters)]
 raw=D.join(x.translate(str.maketrans(enc)) for x in raw.split(D))
 rules=sorted([(v,encode(c,calls)) for c,v in enc.items()],key=lambda kv:(-len(kv[0]),kv[0] in A))
 q=json.dumps
 code='data = '+q(raw)+'\n'
 for k,v in rules:code+='data = replace(data, '+q(k)+', '+q(v)+')\n'
 code+='head = ""\n'
 for t,n in init():code+='head = head + '+(q(t) if n==1 else 'repeat_text('+q(t)+', '+str(n)+')')+'\n'
 return code+'show head + data\n'
wrap={'triska06':triska,'tempo06':tempo}
labels={'triska06':['Triskaidekalogophilia','Mutable ASCII string variables, base-13 indexing and conditional execution / QuickJS'],'tempo06':['TempoVar','Tempo scheduler, flag, macros, command register and bit stream / QuickJS']}
def register(reg):
 reg('triska06','qjs',['--std','--script','/tools/sky58006a.js'],[
 ('+x\n'+'^x;u\n'*65+'<x\n','A\n'),
 ('+a\n+b\n^b;u\n=a;b\n<a\n<b\n','\x01\n'),
 ('+i\n'+'^i;u\n'*49+'+p\n+p\n^p;i\n?p;i;q\n<q','\x01\n'),
 ('*v\n<v','\n')],'esolangs.org/wiki/Triskaidekalogophilia')
 reg('tempo06','qjs',['--std','--script','/tools/sky58006tempo.js'],[
 ('E{0)0)1)0)0)0)0)1)}e','!'),
 ('1:{0)1)}.5*0)1)','A'),('/?0)1)6*0)','@'),
 ('%{1)0)}0)@4*0)1)','A')],'esolangs.org/wiki/TempoVar')
bad={'triska06':['+','^x','?x;y'],'tempo06':['1)','0:0)','{','@']}
