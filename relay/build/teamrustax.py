import teamrustav as v
import teamrustaw as w
from teamrustp import Generated,encoders,D
def bits(s):return ''.join(k+' ' for c in s for k in f'{ord(c):08b}')
base='0 r=[r].1 r=[[]r].'
head=base+'z r='+bits(' ')+'r.'+''.join(c+' r='+bits(c)+'z r.' for c in v.letters.values())+'main='
def gbagbo(s):
 assert s.startswith(w.head) and s.endswith(w.tail)
 item=str.__new__(Generated,head+bits(w.head)+s[len(w.head):-len(w.tail)]+bits(w.tail)+'[].')
 item.target=s.target
 return item
def bqn(item):
 def code(s):return '((⥊2|⌊("'+s+'"-@)÷⌜2⋆⌽↕8)⊏"01")'
 expr=v.bqn(item).split(' ⋄ ')[0]
 return expr+' ⋄ d←'+code(w.head)+'∾s∾'+code(w.tail)+' ⋄ "'+head+'"∾(⥊⍉d≍(≢d)⥊" ")∾"[]."\n'
wrap={'gbagbo':gbagbo,'bqn':bqn}
encoders['gbagbo']=v.emit
labels={'gbagbo':['Gbagbo','Ouroboros Rust']}
def register(reg):
 reg('gbagbo','teamrustax',['main'],[(head+'A B [].','A B '),(base+'main='+bits('P')+'(id *([2*[]] ^ [2*[]])).id z=z.','P')],'github.com/qpliu/esolang/tree/master/gbagbo')
