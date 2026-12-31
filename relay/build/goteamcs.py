from goteaml import line
from json import dumps
def rxscript(s):
 return 'main(){println('+dumps(line(s),ensure_ascii=False)+')}\n'
wrap={'rxscript':rxscript}
labels={'rxscript':['RXScript','liqiongfan/rxscript']}
def register(reg):
 reg('rxscript','goteamcsrxscript',[],[('main(){println(6*7)}','42\n'),(rxscript('abc\n'),'abc\n')],'github.com/liqiongfan/rxscript')
