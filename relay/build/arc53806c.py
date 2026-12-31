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
def n(x):
 return (n(x//4) if x>=4 else '')+':'+')P]D'[x%4]
def encode(s):return s.translate({ord(c):':):>'+n(ord(c))+':O' for c in set(s)})
def bridge(s):
 raw,rules=compress(s,':)P]D>O')
 t="let x='"+raw+"';"
 return t+''.join("x=replace(x,'"+a+"','"+b+"');" for a,b in rules)+"print(x);\n"
wrap={'smile06':emit}
labels={'smile06':['️:)','Martsadas smileys, base-four numbers, cells and branches / QuickJS']}
def register(reg):
 init=lambda k,v:':P:)'+n(k)+':>'+n(v)+':O'
 add=lambda op:':]'+op+n(1)+':>'+n(2)+':>'+n(3)+':O'
 out=lambda k:':):P'+n(k)+':O'
 reg('smile06','qjs',['--std','--script','/tools/arc53806c.js'],[
 (init(1,6)+init(2,7)+add(':]')+out(3),'42'),
 (init(1,65)+':):)'+n(0)+':O','A'),(':):>:P:):]:):O','H'),
 (':D:P'+n(1)+':O'+out(1)+':D:)'+n(1)+':O'+out(2),'0')
 ],'esolangs.org/wiki/%EF%B8%8F:)')
bad={'smile06':[':O',':):>:O',':D:P:P:O','oops']}
