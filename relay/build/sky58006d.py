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
def encode(s):
 return s.translate({ord(c):str(ord(c))+'* 0 -1 0 -1 ' for c in set(s)})
def emit(s):
 assert s.isascii() and '\x00' not in s
 t=Program(D.join(encode(x) for x in s.split(D))+'\n');t.source=s;return t
def bridge(s):
 raw,rules=compress(s,'0123456789')
 t=json.dumps(raw)
 for a,b in rules:t+='.Replace('+json.dumps(a)+','+json.dumps(b)+')'
 return 'print('+t+');\n'
wrap={'jump306':emit}
labels={'jump306':['3Byte2Jump','Five-field subtract, immediate and indirect reads, conditional jumps and byte output / QuickJS']}
def register(reg):
 reg('jump306','qjs',['--std','--script','/tools/sky58006d.js'],[
 ('48* 0 -1 -1 -1','0'),
 ('70* 5* 11 -1 6\n11 0 -1 -1 -1\n0','A'),
 ('70* 4* 16 66 11\n65* 0 -1 -1 -1\n16 0 -1 -1 -1\n0','B'),
 (emit('Hi'),'Hi')
 ],'esolangs.org/wiki/3Byte2Jump')
bad={'jump306':['1','0 0 0 -1 -1','3* a 5 0 6']}
