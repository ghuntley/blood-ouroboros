D='__INSERT_TABLE__'
labels={'quartet03':['Chaotic Quartet 2: Electric Boogaloo','Four-register instrumental arithmetic / C WASI']}
ops={i:'a yells '+str(i)+'\na shouts\n' for i in range(128)}
def table(d,k):return d.translate(ops)
class Quartet(str):pass
def encode(s):
 assert s.isascii()
 t=Quartet(D.join(table(v,'') for v in s.split(D))+'\n')
 t.raw=s;return t
wrap={'quartet03':encode}
def parent(s):
 import string,collections
 raw=s.raw
 counts=collections.Counter(raw.replace(D,''))
 for c in 'abcdef0123456789X':counts[c]+=400000
 alpha=string.ascii_letters+string.digits
 aliases={c:c for c in counts if c in alpha and c!='q'}
 for i,c in enumerate(sorted(set(counts)-set(aliases))):aliases[c]='q'+str(i).zfill(2)
 src=(" "+D+" ").join(v.translate({ord(c):x for c,x in aliases.items()}) for v in raw.split(D))
 recipe=[]
 for key,pattern in zip('!%&~:*@',('686769'*12,'686769'*3,'686769','686767','686774','6867','6767')):
  assert key not in src
  src=src.replace(pattern,key)
  recipe.append(".replaceAll('"+key+"','"+pattern+"')")
 text="'"+src+"'.replaceAll(' ','')"+''.join(reversed(recipe))
 for c in sorted(counts,key=lambda c:(len(aliases[c])==1,counts[c],c)):
  action="String.fromCharCode("+','.join(str(x+128) for x in ops[ord(c)].encode())+")"
  text+=".replaceAll('"+aliases[c]+"',"+action+")"
 for c in sorted(set('a yells\nshouts0123456789')):
  text+=".replaceAll(String.fromCharCode("+str(ord(c)+128)+"),String.fromCharCode("+str(ord(c))+"))"
 return "say("+text+")\n"
hosts={'codescr':parent}
def register(reg):
 reg('quartet03','sky58003b',[],[('b yells 64\nb plays the violin\nb shouts','A'),('a yells 326\na shouts','F'),('c stops playing the viola\nd plays the cello\nc sings\nd sings','-1 1 ')],'esolangs.org/w/index.php?title=Chaotic_Quartet_2:_Electric_Boogaloo&oldid=205390')
