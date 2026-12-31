from goteaml import line
from json import dumps
def gemloop(s):return dumps(line(s),ensure_ascii=False)+'\n'
def refgc(s):
 assert s.startswith('"') and s.endswith('"\n')
 return 'print('+line(s)+');\n'
wrap={'refgc':refgc}
labels={'refgc':['refgc','smasher164/refgc']}
def register(reg):
 reg('refgc','goteamcxrefgc',[],[('print(6*7);','42\n'),(refgc('"abc"\n'),'"abc"\n')],'github.com/smasher164/refgc')
