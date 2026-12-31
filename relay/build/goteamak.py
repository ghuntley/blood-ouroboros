from json import dumps
from goteaml import line
def program(x):return 'procedure main()\nwrite('+x+')\nend\n'
wrap={'icon':lambda s:program(dumps(line(s),ensure_ascii=False))}
labels={'icon':['Icon','goslogan/go-icon']}
def register(reg):
 reg('icon','goteamakicon',[],[(program('6*7'),'42\n'),(wrap['icon']('abc\n'),'abc\n')],'github.com/goslogan/go-icon')
