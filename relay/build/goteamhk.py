from goteaml import line
from json import dumps
def tsharp(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27')
 return "'"+t+"' println\n"
wrap={'tsharp':tsharp}
labels={'tsharp':['T#','Stasenko-Konstantin/Tsharp']}
def register(reg):
 reg('tsharp','goteamhktsharp',[],[('6 7 * println','42\n'),('6 dup + println','12\n'),(tsharp('a"b\nc\n'),'a"b\nc\n')],'github.com/Stasenko-Konstantin/Tsharp')
