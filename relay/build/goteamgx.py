from goteaml import line
from json import dumps
def novel(s):
 return 'import std.io\nfn main() { io.println('+dumps(line(s),ensure_ascii=False)+') }\n'
wrap={'novel':novel}
labels={'novel':['Novel','Dlcuy22/novel']}
def register(reg):
 reg('novel','goteamgxnovel',[],[('import std.io\nfn main() { io.println(6*7) }','42\n'),('import std.io\nfn twice(a int) int { ret a+a }\nfn main() { io.println(twice(21)) }','42\n'),(novel('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/Dlcuy22/novel')
