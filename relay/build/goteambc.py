from goteaml import line
import goteamay
def hyperex(s):return goteamay.hyperex(s).replace(';',chr(92)+'u003b').replace(' ',chr(92)+'u0020')
def anbl(s):
 assert ';' not in s and not any(c.isspace() for c in line(s))
 return '1 SAY "'+line(s)+'"\n2 END\n'
wrap={'anbl':anbl}
labels={'anbl':['ANBL','TheShoutingParrot/anbl']}
def register(reg):reg('anbl','goteambcanbl',[],[('1 PRINTNUM MULTIPLY 6 7\n2 END','42'),(anbl('abc\n'),'abc\n')],'github.com/TheShoutingParrot/anbl')
