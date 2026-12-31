# SPDX-License-Identifier: 0BSD
import string,json
from collections import Counter
import spr52014a as qw
D,AB=qw.D,qw.A
alphabet='EIOPQRTUWY'
names='ghijklmnos'
indices=dict(zip(alphabet,names))
def write(x):return ''.join('p'+indices[c] for c in x)
def prepare():
 last=0;out=''
 for c in alphabet:
  n=ord(c)-64
  out+='+'*(n-last)+'c'+indices[c]
  last=n
 return out
def step(n,a,b):return a*n if n>=0 else b*(-n)
def move(n):return step(n,'>','<')
def delta(n):return step(n,'+','-')
vals=[48,97,51,100,54,88,57,70,42,80,35,110,120,10,32,64,125,0,16,130,160,190,224,250]
cells={(-1 if i%2 else 1)*((i+1)//2):v for i,v in enumerate(vals)}
def setup():
 pos=0;init=''
 for j,v in cells.items():
  init+=move(j-pos)+delta(v);pos=j
 return init+move(-pos)
def tick(n):
 j=min(cells,key=lambda x:abs(x)+abs(n-cells[x]))
 dist=n-cells[j]
 return move(j)+delta(dist)+'*'+delta(-dist)+move(-j)
place={
 'ragebang':('borth','infini39','<rant>\nSCREAM "~"!!!\n</rant>\n'),
 'pyon':('commercial','why39',"print('~'\n"),
 'logos':('seira','demons39',"emit ≔ console.log('~')\n")}
def spell(n,k):
 if k=="infini39":return tick(n)
 if k=='why39':return ''.join('AB' if n>>i&1 else 'AC' for i in range(8))+'kB'
 if k=='demons39':return ''.join('\5'+chr(i+1) for i in range(8) if n>>i&1)+'\11\7\11'
 if k=='aewnn39':return write(qw.qwerty(n))
 raise KeyError(k)
prefix={"infini39":setup(),'demons39':'\1\3'+''.join('\1\5'+chr(i)+'\5'+chr(i) for i in range(1,8))+'\34','aewnn39':prepare()+write('E')}
def code(t,k):return t.translate({ord(c):spell(ord(c),k) for c in set(t)})
class Enc(str):pass
def emit(t,k):
 if k=='aewnn39':t=t.raw
 else:t=t.encode().decode('latin1')
 u=Enc(prefix.get(k,'')+D.join(code(x,k) for x in t.split(D))+{'infini39':'&\n','demons39':'\23\n','aewnn39':write('EY')}.get(k,'\n'))
 u.raw=t;u.key=k
 return u
def host(t,h):
 _,_,fmt=place[h];k=t.key
 s=t.raw
 alphabet=Counter(s.replace(D,'')+AB)
 excludes=set(('Q' if k=='why39' else '')+AB+''.join(spell(ord(c),k) for c in alphabet))
 safe=''.join(c for c in (string.ascii_letters+',-.:;=?@_|') if c not in excludes)
 single=safe[:-6]
 slots=list(single)+[a+b for a in safe[-6:] for b in single]
 mp=dict(zip((c for c,_ in alphabet.most_common()),slots))
 assert len(mp)==len(alphabet),(h,len(slots),len(alphabet))
 rules=[(x,mp[x]) for x in AB]
 rules.extend((mp[x],spell(ord(x),k)) for x in sorted(mp,key=lambda x:-len(mp[x])))
 body=D.join(x.translate(str.maketrans(mp)) for x in s.split(D))
 q=fmt[fmt.index('~')-1]
 def literal(x):return q+json.dumps(x)[1:-1]+q
 txt=literal(prefix.get(k,'')+body+('\23' if k=='demons39' else '&' if k=='infini39' else ''))+''.join('.replaceAll('+literal(a)+','+literal(b)+')' for a,b in rules)
 if h in ('pyon','ragebang'):txt=txt.replace('.replaceAll(','.replace(')
 return fmt.replace(q+'~'+q,txt)
wrap={k:lambda t,k=k:emit(t,k) for _,ls,_ in place.values() for k in ls.split()}
hosts={h:lambda t,h=h:host(t,h) for h in place}
wrap['aewnn39']=lambda t:emit(t,'aewnn39')
def power(t):
 raw=t.raw
 others=[c for c,n in Counter(raw.replace(D,'')).most_common() if c not in AB][:12]
 keys='ABCDEFGHIJKL'
 mapping={ord(c):keys[others.index(c)] if c in others else spell(ord(c),'aewnn39') for c in set(raw)}
 text='"'+D.join(t.translate(mapping) for t in raw.split(D))+write('EY')+'"'
 rules=[(c,spell(ord(c),'aewnn39')) for c in AB]+[(k,spell(ord(c),'aewnn39')) for k,c in zip(keys,others)]
 for a,b in rules:text='Substitute('+text+',"'+a+'","'+b+'")'
 return 'Concatenate("'+prefix['aewnn39']+'",'+text+')\n'
hosts['powerfx']=power
labels={'infini39':['InfiniTick','Cyclic byte tape and conditional skipping / C WASI'],'aewnn39':['AEWNN','Letter variables, counter and nested repeats / C WASI'],'demons39':['Demons','One-byte addressed tape arithmetic and output subset / C WASI'],'why39':['ButWhy','Straight-line base64 bit stack operations and output / C WASI']}
cases={'infini39':[('/&+*','\x01'),('+'*65+'*&','A'),('>+<-->*<&','\x01'),('+/+*\\&&','\x02'),('++*--/x&','\x02')],'aewnn39':[('[8+]cpa','H'),('+++cbr2rb+ca[3pa]','DDD'),('+[3+cpa]','BCD'),('[2[2+]]c p',' D')],
'demons39':[('\3'*65+'\11','A'),('\3'*8+'\7\0\11','@'),('\3'*4+'\1'+'\3'*5+'\7\0\5\1\11','(')],
'why39':[('AAAAAAKQ','\x7f'),('A6','1'),('ACoB','0'),('ACBkoB','0')]}
negative=dict(infini39='*x&',aewnn39='[53+]',demons39='\10\0',why39='kB')
refs=dict(infini39=('InfiniTick',107516),aewnn39=('AEWNN',190968),demons39=('Demons',80085),why39=('ButWhy',161723))
allwrap,alllabels,allhosts=wrap,labels,hosts
def select(k,h):
 def register(reg):
  reg(k,'sun56039a',[k],cases[k],'esolangs.org/w/index.php?title=%s&oldid=%s'%refs[k])
 return {k:allwrap[k]},{k:alllabels[k]},{h:allhosts[h]},register
wrap,labels,hosts,register=select("infini39","ragebang")
