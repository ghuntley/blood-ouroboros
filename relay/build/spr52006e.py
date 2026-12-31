D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Program(str):pass
def table(d,k):
 return encode(d) if k in wrap else d
def emit(s):
 out=Program(prefix+D.join(map(encode,s.split(D)))+suffix)
 out.raw=s
 return out
def compress(s,avoid,protected=False):
 import collections,string
 text=s.raw.replace(D,'')
 letters=sorted(set(text)|set(ABC),key=lambda c:(-text.count(c),c))
 keys=list('ghijklmnopqrsuvwxyz')
 keys+=['t'+a+b for a in keys for b in keys]
 assert not set('~^')&set(avoid)
 def more(i):return '~'+'^'*(i+1)+'~'
 trans={c:c for c in ABC if c not in avoid}
 extras=[c for c in letters if c not in trans]
 for i,c in enumerate(extras):trans[c]=keys[i] if i<len(keys) else more(i-len(keys))
 raw=D.join(t.translate(str.maketrans(trans)) for t in s.raw.split(D))
 subs=[(c,trans[c]) for c in ABC if c in avoid]
 subs+=sorted([(key,encode(c)) for c,key in trans.items()],key=lambda z:-len(z[0]) if len(z[0])>1 else int(z[0] in ABC))
 return raw,subs
prefix=''
suffix=''
def encode(s):return ''.join('ω%d⍒'%b for b in s.encode())
def bridge(s):
 raw,rules=compress(s,'0123456789ω⍒')
 import json
 t='"'+raw+'"'
 for a,b in rules:t='join(split('+t+',"'+a+'"),'+json.dumps(b)+')'
 return t
wrap={'cgol06':emit}
labels={'cgol06':['CGOLOE','Sparse grid with conditional loops and byte output / QuickJS']}
def register(reg):
 reg('cgol06','qjs',['--std','--script','/tools/spr52006e.js'],[
 ('ω64+⍒→ω66⍒←⍒','ABA'),('ω5[-]1⍋','1'),('↑ω17↓ω23↑-⍋↓⍋','1623'),('ω5[→+←-]0→⍋','5')
 ],'esolangs.org/wiki/CGOLOE')
bad={'cgol06':['[+','ω','ω999⍒','?']}
