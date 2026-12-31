from goteaml import line
from json import dumps
def yarik(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'yarik':yarik}
labels={'yarik':['Yarik#','CatProgrammer1/yarik-sharp']}
def register(reg):
 reg('yarik','goteamctyarik',[],[('print(6*7)','42\n'),(yarik('abc\n'),'abc\n')],'github.com/CatProgrammer1/yarik-sharp')
