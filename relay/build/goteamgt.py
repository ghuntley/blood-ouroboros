from goteaml import line
from json import dumps
def obrunelang(s):
 return 'main() => @io.println('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'obrunelang':obrunelang}
labels={'obrunelang':['Rune (oboard)','oboard/rune-lang']}
def register(reg):
 reg('obrunelang','goteamgtobrunelang',[],[('main() => @io.println(6*7)','42\n'),('twice(a: Int32) -> Int32 => a+a\nmain() => @io.println(twice(21))','42\n'),(obrunelang('a"b\nc{d}\n'),'a"b\nc{d}\n')],'github.com/oboard/rune-lang')
