import json,string,re
import ivy50604a as prior,teamrustset01,teamrusto
D=prior.D
ls='\n '+string.ascii_uppercase+string.ascii_lowercase+string.digits+'!"£$%^&*(){}[]-=_+;\'#~@:,.?/>'+chr(60)+chr(92)+'|'+chr(96)+'\t'
def convert(s,fn):return s.translate({n:fn(chr(n)) for n in set(map(ord,s))})
def march(s):return convert(s,lambda c:'c%02dp00'%ls.index(c))
def sona(s):return convert(s,lambda c:str(ord(c))+' ')
def uranium(s):return convert(s,lambda c:':.'+c)
def mm(s):return convert(s,lambda c:str(ord(c))+'mmm m mmmm ')
class Code(str):pass
def link(s,fn,p='',z=''):
 a,b=s.split(D)
 obj=Code(p+fn(a)+D+fn(b)+z);obj.inner=s
 return obj
def squirrel(t):
 p=teamrustset01.squirrel(t.inner)
 lut=json.dumps([sona('set!'+str(n)) for n in range(128)])
 return 'print("toki ");local pieces='+lut+';function emit'+p.split('function emit',1)[1]
def wren(t):
 vals=[march(teamrusto.iebel(chr(n))) for n in range(128)]
 data=json.dumps(t.inner.target).replace('%',r'\%')
 return 'System.write('+json.dumps(march('"'))+')\nvar table='+json.dumps(vals)+'\nvar s='+data+'''
var a=[]
for (b in s.bytes) {
a.add(table[b])
if (a.count==256) {
System.write(a.join())
a=[]
}
}
System.write(a.join())
System.write('''+json.dumps(march('" "" concat'))+')'
def regrep(t):
 s=t.inner
 assert all(chr(x) not in s for x in [1,2,3])
 table=str.maketrans({'.':chr(1),':':chr(2),'k':chr(3)})
 return r'(?<!\.)([^.:k])/://'.replace('://',':.$1')+'\n'+''.join(r'\x0'+str(i)+'/'+c+'\n' for i,c in enumerate('.:k',1))+'//\n'+s.translate(table)+'k'
def compress(x):
 for n in (1024,128,16):x=x.replace(chr(92)*n,chr(128+(1024,128,16).index(n)))
 return x
def spelling(c):
 if ord(c)<128:return str(ord(c))+'mmm m mmmm '
 return '92mmm '+'m '*(1024,128,16)[ord(c)-128]+'mmmm '
def mmstatic(t):return convert(compress(t),spelling)
def retina(t):
 from collections import Counter
 s=compress(t.inner)
 digits=string.ascii_uppercase[:10]
 chars=string.ascii_letters.replace('m','')+'!@#%&<>_,:;/~=-'
 free=[x for x in chars if x not in prior.ABC+digits]
 hist=Counter(s.replace(D,''))
 tags={x:x for x in prior.ABC}
 pool=iter(free+['|'+c for c in free]+['?'+c for c in free])
 for x,_ in hist.most_common():
  if x not in tags:tags[x]=next(pool)
 enc=D.join(x.translate(str.maketrans(tags)) for x in s.split(D))
 l=['^',enc]
 for n,v in enumerate(digits):l+=[str(n),v]
 tags.update(dict(zip(string.digits,digits)))
 for x in sorted(tags,key=lambda c:(-len(tags[c]),hist[c]*len(spelling(c)))):
  l.extend([re.escape(tags[x]),spelling(x)])
 return '\n'.join(l)
from collections import Counter
counts=Counter(prior.gold(prior.ABC))
alphabet=''.join(sorted(set(''.join(prior.g.values())+'<@eR,lm"'),key=lambda c:(-counts[c],c)))
pos={c:(-1 if i%2 else 1)*((i+1)//2) for i,c in enumerate(alphabet)}
def tape():
 lo=min(pos.values());hi=max(pos.values())
 return '3'.join('1'*ord(x) for x in sorted(pos,key=pos.get))+'4'*hi
def ast(s):
 def cmd(x):
  n=pos[x]
  return '3'*n+'4'*(-n)+'8'+'4'*n+'3'*(-n)
 return convert(s,cmd)
def dead(s):
 # For each trip away from the origin the tape pointer is restored.
 # The three cells contain 3, 4 and 8.
 return s.translate(str.maketrans({'3':'p','4':'rpl','8':'rrpll'}))
def start():
 n=0;out=''
 for x in tape():
  v=int(x)
  out+='a'*(v-n)+'s'*(n-v)+'p';n=v
 return out+'a'*(3-n)+'s'*(n-3)+'raaaaraaaaaaaall'
def novice(t):
 s=t.inner.inner
 raw=s.raw
 free=iter(c for c in string.ascii_letters+string.digits+':;,.<>/?(){}[]%+$^&|' if c not in prior.ABC)
 tags={c:c for c in prior.ABC}
 for c in sorted(set(raw.replace(D,''))):
  if c not in tags:tags[c]=next(free)
 mem=D.join(x.translate(str.maketrans(tags)) for x in raw.split(D))
 pairs=[('!',start()+dead(ast('<@eR,lm<"')))]+[(v,dead(ast(prior.g[ord(c)]))) for c,v in tags.items()]
 tail=dead(ast('"'))
 rules=['~'+c+'-'+u for c,u in pairs]+['~#-'+tail]
 labels=[x for c,u in pairs for x in [u,u+'=~']]+[tail]
 return '\n'.join(['~!'+mem+'#','~']+rules+labels)+'\n'
def deadout(s):
 a,b=s[len(tape()):].split(D)
 z=Code(start()+dead(a)+D+dead(b));z.inner=s;return z
wrap={'uranium235':lambda s:link(s,uranium,'','k'),'lrm04':lambda s:link(s,march),'sona04':lambda s:link(s,sona,'toki '),'mm04':lambda s:link(s,mmstatic),'astridec':lambda s:link(s,ast,tape()),'dead04':deadout}
hosts=dict(regrep=regrep,squirrel=squirrel,wren=wren,novice04=novice,retina=retina)
def dyn(d,name):
 if name=="sona04":return sona(teamrustset01.encode(teamrustset01.teamrustr.expand(d)))
 def get(c):
  if name=='uranium235':return uranium(c)
  if name=='lrm04':return march(teamrusto.iebel(c))
  if name=='mm04':return mm(c)
  if name=='astridec':return ast(prior.gold(c))
  return dead(ast(prior.gold(c)))
 return convert(d,get)

labels={
 'uranium235':['Uranium-235','Lazy K-prime M Q R reduction and character identities'],
 'lrm04':['Left-Right March','Directional modulo 100 arithmetic and LSCEF character output'],
 'sona04':['Sona','Integer variables, infix operations, conditional jumps and toki output'],
 'mm04':['Mm','Cell addition, 255 clearing, movement and ASCII output'],
 'astridec':['Astridec','Expanding byte tape, comments and conditional motion'],
 'dead04':['Dead','Signed integer tape and numeric output']}
refs={'uranium235':'Uranium-235&oldid=205495','lrm04':'Left-Right_March&oldid=182864','sona04':'Sona&oldid=88676','mm04':'Mm&oldid=205704','astridec':'Astridec&oldid=160882','dead04':'Dead&oldid=120366'}
tests={
 'uranium235':[(':.4k','4'),('::k:.Akk',''),(':m.X','X'),(':::q.A.Bk','BA'),('::.H.ik','Hi')],
 'lrm04':[('c09p00c32p00','He'),('c98a04p00','A'),('c54m02p00','G'),('c44d02p00','U')],
 'sona04':[('ijo X li 6 mute 7\nnanpa X','42'),('ijo X li 3\nma Loop\nnanpa X\nijo X li X ante 1\nken X la tawa Loop','321'),('toki 72 105','Hi')],
 'mm04':[('72mmm\nm\n29mmm\nm','He'),('255mmm mm 65mmm m','A'),('88mmm m mmmm 89mmm m','XY')],
 'astridec':[('1'*65+'89','A'),('1'*65+'3'+'1'*66+'848','BA'),('6*skip*1126'+'1'*67+'8','C')],
 'dead04':[('apapapap','1234'),('spsp','-1-2'),('aarasplp','02')]}
bad=dict(uranium235=':k',lrm04='c98p00',sona04='toki x',mm04='mmm',astridec='7',dead04='i')
def register(reg):
 for k in labels:
  reg(k,'python',['-B','/tools/spr52004a.py',k],tests[k],'esolangs.org/w/index.php?title='+refs[k])
