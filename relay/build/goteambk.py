from json import dumps
from goteaml import line
def codexlang(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'codexlang':codexlang}
labels={'codexlang':['CodeX','Andrey147-ai/CodeX']}
def register(reg):reg('codexlang','goteambkcodexlang',[],[('print(6*7)','42\n'),(codexlang('abc\n'),'abc\n')],'github.com/Andrey147-ai/CodeX')
