import sun56023d as old
import collections,string
D='__INSERT_TABLE__'
info={'bsq61':('BSQBL',196051,'Circular queue, destructive tests, arithmetic, byte output / C WASI')}
labels={'bsq61':[info['bsq61'][0],info['bsq61'][2]]}
checks={'gello23':("'abba'.replace('b','ee').concat('!')","aeeeea!")}
tests={'bsq61':[('>'+'+'*65+'".+.','AB'),('>[+]'+'>'+'+'*32+'.',' '),('>'+'+'*67+'>.<','C'),('>+++"[-"]'+'+'*90+'.','Z')]}
bad={'bsq61':'+'}
def register(reg):
 def prior(k,v,args,t,r):
  if k=='gello23':reg(k,v,['-B','/tools/sky58061b/gello.py'],t+[checks[k]],r)
 old.register(prior)
 reg('bsq61','sky58061b',['bsq61'],tests['bsq61'],'esolangs.org/w/index.php?title=BSQBL&oldid=196051')
A='0123456789abcdefX'
init='>'+'+'*52+'>'+ '<+'*99
def unit(c):
 n=ord(c); a=52 if n<76 else 99; m=n-a
 # Change one of two cells, duplicate, consume the copy, undo and restore orientation.
 v='<' if a==99 else ''
 return v+('+<' if m>0 else '-<')*abs(m)+'"<.'+('-<' if m>0 else '+<')*abs(m)+v
def dyn(d,k):return d.translate({ord(c):unit(c) for c in set(d)})
class Program(str):pass
def emit(s):
 assert s.isascii()
 p=Program(init+D.join(dyn(t,None) for t in s.split(D)));p.raw=s;return p
def gello(t):
 x=t.raw
 order=[c for c,n in collections.Counter(x.replace(D,'')+A).most_common()]
 markers='ABCDEFGHI'
 alphabet=''.join(c for c in string.ascii_letters+'!@#$%&*()[]:;,_~?{}|^/=' if c not in A+markers)
 keys=list(alphabet[:-4])+[u+v for u in alphabet[-4:] for v in alphabet[:-4]]
 rest=[c for c in order if c not in A]
 lut={c:c for c in A};lut.update(zip(rest,keys))
 moves=list(zip('ABCDEFGHI',['+<'*16,'-<'*16,'+<'*4,'-<'*4,'+<','-<','"<.','++++','<+'*11]))
 def packed(c):
  v=unit(c)
  for a,b in moves:v=v.replace(b,a)
  return v
 # Directly spell infrequent units when shorter than a replacement call.
 inline={c for c in rest if x.count(c)*(len(packed(c))-len(lut[c]))<len(packed(c))+17}
 for c in inline:lut[c]=packed(c)
 body='>'+'H'*13+'>'+ 'I'*9 +D.join(z.translate(str.maketrans(lut)) for z in x.split(D))
 expr="'"+body+"'"
 for a,b in [(lut[c],packed(c)) for c in reversed(order) if c not in inline]+moves:
  expr+=".replace('"+a+"','"+b+"')"
 return expr
wrap={'bsq61':emit}
prior={'gello23':gello}
chains={12:['gello23 bsq61 cml23']}
def compact_sf(s):
 import re
 # A MATLAB character array may concatenate string literals and char(code) vectors.
 raw=s.raw
 assert raw.isascii()
 def literal(t):
  return "'"+t+"'"
 def vector(t):
  return "char(["+' '.join(str(ord(c)) for c in t)+"])"
 def fragment(x):
  # Minimize source length by switching between char vectors and strings.
  costs=(0,0);back=[]
  for i,c in enumerate(x):
   plain,nums=costs
   v=ord(c)
   a=(plain+(1 if i else 3),0)
   b=(nums+(1 if i else 9)+len(str(v)),1)
   a=min(a,(nums+4,1));b=min(b,(plain+10+len(str(v)),0))
   if v<32 or v in (34,39,92):a=(10**15,0)
   costs=(a[0],b[0]);back.append((a[1],b[1]))
  mode=int(costs[1]<costs[0])
  parts=[];end=len(x)
  for i in reversed(range(len(x))):
   nxt=back[i][mode]
   if nxt!=mode or i==0:
    parts.append((vector if mode else literal)(x[i:end]));end=i
   mode=nxt
  return ' '.join(reversed(parts))
 joined=' '.join(fragment(v) for v in (raw.split(D)[0],D,raw.split(D)[1]))
 return "Emit\nen: s = ["+joined+"];\nfprintf('%c%c%c0?',36,95,10);\nfor i=1:length(s)\nfprintf('+%d.-%d',s(i),s(i));\nend\n"
prior['stateflow16']=compact_sf
