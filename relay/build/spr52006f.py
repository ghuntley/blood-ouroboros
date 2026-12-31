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
 keys=list('hijklpqrvwxz')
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
def encode(s):return ''.join('sus %d\namogus\nsussy\n'%b for b in s.encode())
def bridge(s):
 from json import dumps
 raw,rules=compress(s,'0123456789amogusy')
 t='"'+raw+'"'
 for a,b in rules:t='(string.join '+dumps(b)+' (string.split "'+a+'" '+t+'))'
 return 'import io from "io"; import string from "string"; io.print '+t+';\n'
wrap={'sussylang06':emit}
labels={'sussylang06':['SussyLang','Case-insensitive line VM with stack and branches / QuickJS']}
def register(reg):
 reg('sussylang06','qjs',['--std','--script','/tools/spr52006f.js'],[
 ('SuS 6\nsus 7\ncrew\nsussybaka','42'),('sus 64\nsus 1\nimposter\namogus','A'),
 ('sus 0\ntask\nsus 8\nsussybaka','0'),('sus 3\namongdrip\ncrew\nsussybaka','9')
 ],'esolangs.org/wiki/SussyLang')
bad={'sussylang06':['amogus','sus x','crew','bad']}
