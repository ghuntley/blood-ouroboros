from goteaml import line
from json import dumps
def turtlenm(s):
 return 'show '+dumps(line(s),ensure_ascii=False).replace('{',chr(92)+'{')+' .\n'
wrap={'turtlenm':turtlenm}
labels={'turtlenm':['Turtle (Nigele McCoy)','NigeleM/Turtle']}
def register(reg):
 reg('turtlenm','goteamgsturtlenm',[],[('show 6 * 7 .','42\n'),('show "6 * 7 = {6 * 7}" .','6 * 7 = 42\n'),(turtlenm('a"b\nc{d}\n'),'a"b\nc{d}\n')],'github.com/NigeleM/Turtle')
