from goteaml import line
from json import dumps
def crispx(s):return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
wrap={'crispx':crispx}
labels={'crispx':['crisp (XelXen)','XelXen/crisp']}
def register(reg):
 reg('crispx','goteamngmcrispx',['-'],[('fn twice(n) { return n + n; } print(twice(21));\n','42\n'),(crispx('a\nb\n'),'a\nb\n')],'github.com/XelXen/crisp')
