from teamrustp import Generated,encoders,D
from functools import lru_cache
base='main Y{[Y<Y{break}][I _<Y{break}][Y<I{break}][O _<Y{break}]'
tail='break}'
@lru_cache(None)
def emit(c):return ''.join('[O<Y{break}]' if ord(c)>>j&1 else '[O<N{break}]' for j in range(8))
def aiscript(item):
 a,b=item.target.split(D)
 import third
 def code(s):
  return third.wrap['aiscript'](s)[3:]+'.to_charcode_arr().map(@(n){[1,2,4,8,16,32,64,128].map(@(i){if (n % (2 * i)) < i "[O<N{break}]" else "[O<Y{break}]"}).join("")}).join("")'
 d='"'+D+'"'
 for c in 'abe':d+='.replace("'+c+'","'+c.upper()+'")'
 for c in '0123456789abcdefX':d+='.replace("'+(c.upper() if c in 'abe' else c)+'","'+emit(c)+'")'
 return '<: ["'+base+'",'+code(a)+','+d+','+code(b)+',"'+tail+'"].join("")' 
wrap={'denver':lambda s:Generated(s,emit,base,tail),'aiscript':aiscript}
encoders['denver']=emit
labels={'denver':['Denver-Augusta-Harrisburg','Ouroboros Rust']}
def register(reg):
 reg('denver','teamrustbd',['denver'],[(base+emit('A')+tail,'A'),(base+'X<[worker self][Z _<X{break}]Z=Y break '+emit('B')+tail+'worker P{[P<self{break}]break}','B')],'github.com/qpliu/esolang/tree/master/denver')
