from goteaml import line
from json import dumps
def velice(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'velice':velice}
labels={'velice':['Velice','samwise1776/velice']}
def register(reg):
 reg('velice','python',['-B','/tools/pymuz30/start.py'],[('let n = 6\nprint(n * 7)\n','42\n'),('var a = "hi"\nprint(a + "!")\n','hi!\n'),(velice('x"y\\Z\nA\n'),'x"y\\Z\nA\n')],'github.com/samwise1776/velice')
