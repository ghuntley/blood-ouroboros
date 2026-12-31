from goteaml import line
from json import dumps
def ale(s):return '(println '+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'ale':ale}
labels={'ale':['Ale','kode4food/ale']}
def register(reg):
 reg('ale','goteamngsale',[],[('(println ((lambda (x) (* x 7)) 6))\n','42\n'),(ale('a"b\n'),'a"b\n')],'github.com/kode4food/ale')
