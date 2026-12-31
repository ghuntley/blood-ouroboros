"""Optional compact Exechars profile for the group 7 bridge."""
import spr52015b as prev
import spr52015e as lj
import ivy50648a as iv
alpha=lj.alpha
D=lj.D
static='0123456789abcdef\n'
def table(d):
 return d.translate({ord(c):'/'+format(i,'x') for i,c in enumerate(alpha)})
def calls(s):
 return ''.join('/'+format(17+static.index(chr(int(n))),'x') for n in s.split('.') if n)
def exechars(s):
 if not hasattr(s,'payload'):return prev.exechars(s)
 keys='0123456789acn*+|'
 lookup={c:format(i,'x') for i,c in enumerate(keys)}
 def show(t):return ''.join('o'+lookup[c] for c in t)
 defs=''.join('r'+format(ord(c),'x')+'+'+v for c,v in lookup.items())
 bodies=[lj.table(c) for c in alpha]+[lj.body(str(ord(c))+'.') for c in static]
 defs+=''.join('('+format(i,'x')+show(t)+')' for i,t in enumerate(bodies))
 v=prev.Generated(defs+D.join(calls(x) for x in s.payload[:-1].split(D))+show('|')+'t')
 v.prefix=defs;v.tail=show('|')+'t';v.payload=s.payload
 return v
wrap={'exechars':exechars}
labels={}
def register(reg):pass
