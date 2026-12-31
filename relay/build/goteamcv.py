from goteaml import line
from json import dumps
def jeva(s):
 return 'input start\noutput out\non start { emit out('+dumps(line(s),ensure_ascii=False)+') }\n'
wrap={'jeva':jeva}
labels={'jeva':['Jeva','jeva-lang/jeva-go']}
def register(reg):
 reg('jeva','goteamcvjeva',[],[('input start\noutput out\non start { if (true) { emit out(42) } }','42\n'),(jeva('abc\n'),'abc\n')],'github.com/jeva-lang/jeva-go')
