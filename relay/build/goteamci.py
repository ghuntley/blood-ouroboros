from goteaml import line
from json import dumps
def program(value):
 return dumps(dict(name='relay.rinha',expression=dict(kind='Print',value=value)),ensure_ascii=False,separators=(',',':'))+'\n'
def rinha(s):
 return program(dict(kind='Str',value=line(s)))
wrap={'rinha':rinha}
labels={'rinha':['Rinha (JSON AST)','ericklima-ca/gorinha']}
def register(reg):
 p=program(dict(kind='Binary',op='Mul',lhs=dict(kind='Int',value=6),rhs=dict(kind='Int',value=7)))
 reg('rinha','goteamcirinha',[],[(p,'42\n'),(rinha('abc\n'),'abc\n')],'github.com/ericklima-ca/gorinha')
