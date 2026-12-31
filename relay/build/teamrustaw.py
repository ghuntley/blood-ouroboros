import string
import teamrustav as v
from teamrustp import Generated,encoders,D
chars=sorted(set(v.head+v.tail))
keys=dict(zip(chars,sorted(set(string.ascii_letters+string.digits+'@:+-')-set(v.letters.values())-set('01'))))
assert len(keys)==len(chars)
def bits(c):return ' '.join(f'{ord(c):08b}'[::-1])
def encode(s):return ''.join(keys[c]+' ' for c in s)
head='LET '+','.join([keys[c]+'='+bits(c) for c in chars]+[c+'='+keys[c]+' '+keys[' '] for c in v.letters.values()])+' IN '+encode(v.head)
tail=encode(v.tail)+'_.'
def pointless(s):
 assert s.startswith(v.head) and s.endswith(v.tail)
 item=str.__new__(Generated,head+s[len(v.head):-len(v.tail)]+tail)
 item.target=s.target
 return item
def bqn(item):return v.bqn(item).replace('"'+v.head+'"','"'+head+'"').replace('"'+v.tail+'"','"'+tail+'"')
wrap={'pointless':pointless,'bqn':bqn}
encoders['pointless']=v.emit
labels={'pointless':['Pointless','Ouroboros Rust']}
def register(reg):
 reg('pointless','teamrustaw',['pointless'],[('LET x='+bits('A')+' IN x x _.','AA'),('(_,_,('+bits('B')+' _,'+bits('C')+' _)) 1 _.','BC')],'github.com/qpliu/esolang/tree/master/pointless')
