import json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
start='흑백요리사2 히든백수저 최강록 '
end=' 백수저 최강록 우승\n'
def scope(s):return start+s+end
def enc(s):return s.translate({ord(c):c+',' for c in A})
def emit(s):
 keys=sorted(set(s.replace(D,'')+A))
 assert s.isascii()
 names={c:(c if c in A else 'v'+str(ord(c))) for c in keys}
 powers=['p'+str(i) for i in range(7)]
 code=['나야 '+','.join(powers+list(names.values())),'p0 조려']
 for i in range(1,7):code.append(f'p{i},p{i-1},p{i-1} 조려')
 for c in keys:
  args=[p for i,p in enumerate(powers) if ord(c)&(1<<i)]
  if args:code.append(','.join([names[c]]+args)+' 조려')
 a,b=s.split(D)
 body=''.join(names[c]+',' for c in a)+D+','.join(names[c] for c in b)
 return scope(' '.join(code)+' '+body+' 을')
def producer(s):
 a,b=s[:-1].split(D)
 return 'onflag { d = "'+D+'"; i = 1; t = ""; repeat length d { t = t & d[i] & ","; i = i + 1; } say '+json.dumps(a)+' & t & '+json.dumps(b)+'; }\n'
wrap={'ckr48':emit}
labels={'ckr48':['CKR-Lang','Braising arithmetic, integer ingredients and Unicode plating / CPython WASI']}
negative=scope('a 을')
tests=[(scope('나야 a a 조려 a 조리고 a 을'),'\x02'),(scope('나야 n n,뾰족뾰족 조려 n 앙 n 을'),'\x01'),(scope('나야 가,나 가 조려 나,가,가 조려 나,가 조린다 나,가 을'),'\x01\x01'),(scope('나야 x x 조려 '+'x 조리고 '*6+'x 조려 x 을'),'A')]
def register(reg):
 import comet19c
 reg('goboscript','python',['-B','/tools/sun56048c/gobo.py'],comet19c.controls+[('onflag { d = "xy"; i = 1; z = "b"; repeat length d { z = z & d[i] & ":"; i = i + 1; } say z; }','bx:y:\n')],'aspizu.github.io/goboscript/language/control-flow/')
 reg('ckr48','python',['-B','/tools/sun56048c/ckr.py'],tests,'esolangs.org/w/index.php?title=CKR-Lang&oldid=194352')
