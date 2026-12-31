from teamrustp import Generated,encoders
from functools import lru_cache
from json import dumps as q
def name(i):return 'A'+f'{i:07b}'[::-1]
def fn(i):return name(i)+'():={'+''.join(['w( 0 ).','w(0+0).'][i>>b&1] for b in range(7))+'w(0)}.'
head='w(x):=write.'+''.join(map(fn,range(128)))
@lru_cache(None)
def emit(c):return name(ord(c))+'().'
def uiua(item):
 return '''""
join : '''+q(item.target)+'''
Names = rows(join "A") select bits range 128 "01"
Calls = rows(join : "().") Names
Bodies = rows(deshape) select bits range 128 ["w( 0 )." "w(0+0)."]
Defs = rows(join) rows(join : "():={") Names rows(join : "w(0)}.") Bodies
deshape select -@\\0 : Calls
join deshape Defs
join "w(x):=write."'''
wrap={'tower_annoy':lambda s:Generated(s,emit,head),'uiua':uiua}
encoders['tower_annoy']=emit
labels={'tower_annoy':['Tower of Annoy','qpliu Go']}
def register(reg):
 reg('tower_annoy','teamrustba',['annoy'],[('w(x):=write.'+fn(65)+emit('A'),'A'),('w(x):=write.'+fn(67)+emit('C')*2,'CC')],'github.com/qpliu/esolang/tree/master/annoy')
