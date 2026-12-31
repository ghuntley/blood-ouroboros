import collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def _create_ops():
 words={i:'000'+format(i,'03b') for i in range(8)}
 for _ in range(4):
  for a,x in list(words.items()):
   for b,y in list(words.items()):
    for v,op in ((a+b,'011'),(a^b,'100'),(a*b,'110')):
     if v<256 and (v not in words or len(words[v])>len(x)+len(y)+3):words[v]=x+y+op
 return [words[n]+'111' for n in range(256)]
_ops=_create_ops()
_trit_lut={i:_ops[i].translate({48:'.',49:'>.<'}) for i in range(256)}
def packed(x):return x.translate(_trit_lut)
def table(d):return packed(d)
def imitate(s):
 import sky58006c
 t=sky58006c.emit(s)
 u=Source(t[:-1]);u.source=t.source
 return u
def emit(s):
 if not hasattr(s,'source'):
  assert set(s)<={'0','1','2'}
  return '^'+''.join('0'+'+'*int(x)+'.' for x in s)+'\n'
 t=Source('^>+<' + D.join(map(packed,s.source.split(D))) + '\n');t.raw=s.source
 return t
def vow(t):
 raw_src=t.raw
 chars=list(A)+[c for c,_ in collections.Counter(raw_src.replace(D,'')).most_common() if c not in A]
 keys='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPRSTUVWYZ'
 enc={c:c for c in A}
 for i,c in enumerate(x for x in chars if x not in enc):
  enc[c]=keys[i] if i<len(keys) else 'Q'+keys[i//len(keys)]+keys[i%len(keys)]
 text=D.join(x.translate(str.maketrans(enc)) for x in raw_src.split(D))
 rules=[(enc[c],_trit_lut[ord(c)]) for c in sorted(chars,key=lambda c:(-len(enc[c]),c in A))]
 tick=chr(96);q=lambda s:tick+s+tick
 expr=q('^>+<' + text)
 for a,b in rules:expr=f'replace({expr},{q(a)},{q(b)})'
 return f'print({expr})'
wrap={'tritape15':emit}
prior={'vow':vow,'imitate06':imitate}
labels={'tritape15':['TriTape','Ternary tape and accumulator, two loop predicates / C WASI']}
def register(reg):
 reg('tritape15','sky58015a',[],[('^<v>>>>>{^+.<v=}','11111'),('v+.+.+.','210'),('^[<.v]{^}.','11'),('^>+<.>.','01')],'esolangs.org/w/index.php?title=TriTape&oldid=124600')
