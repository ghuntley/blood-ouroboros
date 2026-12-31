from json import dumps
from goteaml import line
def app(body):
 return 'module app.main\nimport std.os.io.{Stdio}\npub fn main() effects { Stdio } {\n '+body+'\n}\n'
def sheer(s):
 assert chr(36)+'{' not in s
 return app('Stdio.println('+dumps(line(s),ensure_ascii=False)+')')
wrap={'sheer':sheer}
labels={'sheer':['Sheer','sheerlang/sheer']}
def register(reg):
 reg('sheer','goteamdysheer',[],[(app('let n = 6 * 7\n Stdio.println("${n}")'),'42\n'),(sheer('abc\n'),'abc\n')],'github.com/sheerlang/sheer')
