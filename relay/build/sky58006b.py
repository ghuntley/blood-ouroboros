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
def pair(s):return '('+s+')'
def count(n):return pair('()'*n)
def nibble(n):return pair(''.join(count(int(c)) for c in format(n,'04b')))
def char(c):return pair(''.join(nibble(int(n,16)) for n in format(ord(c),'x').zfill(2)))
def encode(s):return s.translate({ord(c):char(c) for c in set(s)})
def string(s):return pair(count(5)+count(2)+pair(s))
def show(x):return pair(count(4)+x)
def emit(s):
 t=Program(pair(show(string(D.join(encode(x) for x in s.split(D)))))+'\n')
 t.source=s;return t
def bridge(s):
 raw,rules=compress(s,'()')
 code='set txt to "'+pair(show(string(raw)))+'"\n'
 for a,b in rules:code+='set txt to replace "'+a+'" with "'+b+'" in txt\n'
 return code+'say txt\n'
wrap={'folders06':emit}
labels={'folders06':['BracketFolders','Nested folder syntax, typed literals, expressions, variables and control flow / QuickJS']}
def register(reg):
 lit=lambda n:pair(count(5)+count(0)+char(chr(n)))
 exp=lambda op,x,y:pair(count(op)+x+y)
 reg('folders06','qjs',['--std','--script','/tools/sky58006b.js'],[
  (emit('Hello, World!'),'Hello, World!'),(pair(show(exp(3,lit(6),lit(7)))),'42'),
  (pair(show(exp(2,lit(9),lit(4)))),'5'),
  (pair(pair(count(0)+pair(count(1))+pair(show(lit(8))))),'8')
 ],'esolangs.org/wiki/BracketFolders')
bad={'folders06':['(()','(()()))','(a)']}
