import json,string
import ivy50604a as prior
D=prior.D
def convert(s,fn):return s.translate({n:fn(chr(n)) for n in set(map(ord,s))})
def craw(s):return convert(s,lambda c:'sav %d ref\n'%ord(c))
class Code(str):pass
def link(s,fn,p='',z=''):
 a,b=s.split(D)
 obj=Code(p+fn(a)+D+fn(b)+z);obj.inner=s
 return obj
from collections import Counter
def pike(t):
 s=t.inner
 # Quote all symbols which appear in the expansion alphabet.
 chars=string.ascii_letters+'!@#%&<>_,:;/~=-'
 hist=Counter(s.replace(D,''))
 tags={x:x for x in prior.ABC}
 free=[x for x in chars if x not in prior.ABC+'savrefABCDEFGHIK~!QVJZ@&']
 pool=iter(free+['|'+c for c in free]+['?'+c for c in free])
 for x,_ in hist.most_common():
  if x not in tags:tags[x]=next(pool)
 enc=D.join(x.translate(str.maketrans(tags)) for x in s.split(D))
 z=json.dumps(enc)
 def rep(z,x,y):return 'replace('+z+','+json.dumps(x)+','+json.dumps(y)+')'
 for x in sorted(tags,key=lambda c:(-len(tags[c]),hist[c])):
  z=rep(z,tags[x],'~'+''.join('ABCDEFGHIK'[int(k)] for k in str(ord(x)))+'!')
 for n in range(10):z=rep(z,'ABCDEFGHIK'[n],str(n))
 return 'int main() { string text = '+rep(rep(z,'~','sav '),'!',' ref'+chr(10))+'; write("%s",text); return 0; }\n'
wrap={'craw04':lambda s:link(s,craw)}
def dyn(d,name):return craw(d)
labels={'craw04':['Crawssembly','Register arithmetic and text output']}
bad={'craw04':'sav 1 r100'}
tests={
 'craw04':[('sav 72 ref\nsav 105 ref\n','Hi'),('sav 17 r02\ncal add 25 r02\nio text int r01','42'),('sav 64 r03\ncal xor 1 r03\nio text char r01','A')],
}
def register(reg):reg('craw04','python',['-B','/tools/spr52004b.py','craw04'],tests['craw04'],'esolangs.org/w/index.php?title=Crawssembly&oldid=206781')
