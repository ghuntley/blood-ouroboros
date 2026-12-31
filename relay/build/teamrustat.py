from teamrustp import Generated,encoders
from json import dumps
from functools import lru_cache
@lru_cache(None)
def emit(c):return f'OUT {ord(c)}\n'
header=''.join(f'INC {i}\n'*i for i in range(128))
def lil(item):
 return '''("" fuse each i in range 128 "" fuse i take list "INC %i\n" format i end),("" fuse each c in '''+dumps(item.target)+''' "OUT %i\n" format "%a" parse c end)'''
wrap={'prscnt':lambda s:Generated(s,emit,header),'lil':lil}
encoders['prscnt']=emit
labels={'prscnt':['PRSCNT','Ouroboros Rust']}
def register(reg):
 reg('prscnt','teamrustat',['prscnt'],[('INC x\n'*65+'OUT x','A'),('SET x\nINC y,y,y\nEQU x,y\nOUT x',chr(3))],'github.com/Hakerh400/esolangs/tree/master/src/langs/prscnt')
