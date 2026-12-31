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
suffix='\n'
def encode(s):return s.translate({ord(c):chr(96)+str(ord(c))+chr(96)+';.;' for c in set(s)})
def bridge(s):
 raw,rules=compress(s,'0123456789;.'+chr(96))
 return 'दर्शय("'+raw+'"'+''.join('.split("'+a+'").join("'+b+'")' for a,b in rules)+')\n'
wrap={'alephbytes06':emit}
labels={'alephbytes06':['ℵ₀ Bytes ^ ^','Unicode stack, quoted pushes, arithmetic and character output / QuickJS']}
def register(reg):
 tick=chr(96)
 def n(i):return tick+str(i)+tick+';'
 reg('alephbytes06','qjs',['--std','--script','/tools/arc53806b.js'],[
 (n(6)+n(7)+'乘;:;','42'),('"ok";反;..;','ok'),(n(64)+'增;.;','A'),
 (n(7)+n(20)+'减;:;','13')],'esolangs.org/wiki/%E2%84%B5%E2%82%80_Bytes_%5E_%5E')
bad={'alephbytes06':['.;','"bad";@;','加;','"hi"']}
