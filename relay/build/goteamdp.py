from json import dumps
from goteaml import line
def sollang(s):return 'Console.print('+dumps(line(s),ensure_ascii=False)+');\n'
wrap={'sollang':sollang}
labels={'sollang':['SOL (Scripting Object Language)','LKTeloeken/sol-lang']}
def register(reg):
 reg('sollang','goteamdpsollang',[],[('Console.print(6*7);','42\n'),(sollang('abc\n'),'abc\n')],'github.com/LKTeloeken/sol-lang')
