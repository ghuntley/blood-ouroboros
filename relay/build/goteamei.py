from goteaml import line
from json import dumps
def app(expr):
 return 'import "std/io"\nfn main() {\n println('+expr+')\n}\n'
def cero(s):
 return app(dumps(line(s),ensure_ascii=False))
wrap={'cero':cero}
labels={'cero':['Cero','deltama37/cero + wazero']}
def register(reg):
 reg('cero','goteameicero',[],[(app('intToString(6*7)'),'42\n'),(cero('abc\n'),'abc\n')],'github.com/deltama37/cero')
