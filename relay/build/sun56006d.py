import string,collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
ops=['1%x\n2%x\nc0\n'%(i%16,i//16) for i in range(256)]
def encode(t):return ''.join(ops[i] for i in t.encode())
def table(d,k):return encode(d) if k=='cattaratus06' else d
class Program(str):pass
def emit(s):
 t=Program('80\n'+D.join(encode(x) for x in s.split(D))+'  \n')
 t.raw=s;return t
def bridge(s):
 import json
 chars=list(A)+[c for c,_ in collections.Counter(s.raw.replace(D,'')).most_common() if c not in A]
 keys='ghijklmnopqsuvwxyzABCDEFGHIJKLMNOPRSTUVWYZ'
 enc={c:c for c in A}
 for j,c in enumerate(t for t in chars if t not in 'X'):
  enc[c]=keys[j] if j<len(keys) else 'Q'+keys[(j-len(keys))//len(keys)]+keys[(j-len(keys))%len(keys)]
 raw=D.join(t.translate(str.maketrans(enc)) for t in s.raw.split(D))
 rules=[(c,enc[c]) for c in A[:-1]]
 freq=collections.Counter(s.raw.replace(D,''))
 expand=sorted(enc,key=lambda c:(-len(enc[c]),c in A,freq[c]))
 rules+=[(enc[c],encode(c)) for c in expand]
 # Standalone prolog and terminator are encoded as reserved characters.
 t=json.dumps('r'+raw+'t')
 rules+=[('r','80\n'),('t','  ')]
 code='set tape to '+t+'\n'
 for a,b in rules:code+='set tape to replace(tape,'+json.dumps(a)+','+json.dumps(b)+')\n'
 return code+'say tape\n'
wrap={'cattaratus06':emit}
labels={'cattaratus06':['Cattaratus','Two-dimensional nybble selection, movement, skips and output / QuickJS']}
def register(reg):
 reg('cattaratus06','qjs',['--std','--script','/tools/sun56006d.js'],[
 ('7512c \n00140 ','A'),('80\n12\n24\nc0\n  ','B'),
 ('75012c \n000340 ','C'),('7512cc \n000300 ','00')
 ],'esolangs.org/wiki/Cattaratus')
bad={'cattaratus06':['8','8\nx','70']}
