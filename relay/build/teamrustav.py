import teamrustau as f
import teamrustan as sm
from teamrustp import Generated,encoders
letters=dict(zip('ABCDEFGHIJKLMNOPQxy+|()','ABCDEFGHIJKLMNOPQxyRSTU'))
def seq(c):return ''.join('i ' if ord(c)&(1<<j) else 'o ' for j in range(8))
base='z=0z,z.o t=1t,z.i t=1z,t.'
head=base+''.join(a+' t='+seq(c)+'t.' for c,a in letters.items())+'main='
tail='1z,z.'
def emit(c):return sm.names[c]+' '
def rename(s):return ''.join(letters[c] for c in s)
def beets(s):
 item=str.__new__(Generated,head+sm.D.join(''.join(c+' ' for c in rename(u)) for u in s.split(sm.D))+tail)
 item.target=s.target
 return item
def bqn(item):
 expr=f.bqn(item).strip().replace(f.head, rename(f.head)).replace(f.tail, rename(f.tail))
 return 's←'+expr+' ⋄ "'+head+'"∾(⥊⍉s≍(≢s)⥊" ")∾"'+tail+'"\n'
wrap={'beets':beets,'bqn':bqn}
encoders['beets']=emit
labels={'beets':['Beets','Ouroboros Rust']}
def register(reg):
 reg('beets','teamrustav',['main'],[(head+'A B 1z,z.','AB'),(base+'main='+seq('P')+tail,'P')],'github.com/qpliu/esolang/tree/master/beets')
