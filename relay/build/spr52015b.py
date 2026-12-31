import ivy50648a as iv
import spr52015e as lj
D=lj.D
alphabet='0123456789.'
def calls(s):return ''.join('/'+format(alphabet.index(c),'x') for c in s)
def table(d):return d.translate({ord(c):calls(iv.table(c,'smellivy')) for c in lj.alpha})
class Generated(str):pass
def exechars(s):
 keys='0123456789acn*+|'
 if not hasattr(s,'payload'):keys=''.join(sorted(set(s)))
 lookup={c:format(i,'x') for i,c in enumerate(keys)}
 def show(t):return ''.join('o'+lookup[c] for c in t)
 defs=''.join('r'+format(ord(c),'x')+'+'+v for c,v in lookup.items())
 if not hasattr(s,'payload'):return defs+show(s)+'t'
 defs+=''.join('('+format(i,'x')+show(lj.literal(c))+')' for i,c in enumerate(alphabet))
 v=Generated(defs+D.join(calls(x) for x in s.payload[:-1].split(D))+show('|')+'t')
 v.prefix=defs;v.tail=show('|')+'t';v.payload=s.payload
 return v
wrap={'exechars':exechars}
labels={'exechars':['Exechars','Hex variables, functions and repetition / C WASI']}
def register(reg):
 reg('exechars','spr52015b',[],[('r42+1-1o1t','A'),('rf+2n2t','15'),('r3+0r4n0t','3333'),('r45+0(0o0)/0/0t','EE')],'esolangs.org/w/index.php?title=Exechars&oldid=191827')
