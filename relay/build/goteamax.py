from goteaml import line
from json import dumps
def kk(s):return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
wrap={'kkye':kk}
labels={'kkye':['go-lang (6KKYE9)','6KKYE9/go-lang']}
def register(reg):reg('kkye','goteamaxkkye',[],[('let f = fn(x) -> x * 7; print(f(6));','42\n'),(kk('abc\n'),'abc\n')],'github.com/6KKYE9/go-lang')
