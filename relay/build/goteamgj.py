from goteaml import line
from json import dumps
def cattleya(s):
 assert "'" not in s and '\n' not in line(s)
 return "#INDENTATED\nprint('"+line(s)+"')\n"
def bangla(s):
 t=dumps(line(s),ensure_ascii=False).replace("'",chr(92)+'x27').replace(')',chr(92)+'x29').replace('true',chr(92)+'x74rue').replace('false',chr(92)+'x66alse')
 return 'dekhao '+t+' # result\n'
wrap={'cattleya':cattleya}
labels={'cattleya':['Cattleya','justlebadura/cattleyaLang']}
def register(reg):
 reg('cattleya','python',['-B','/tools/goteamgj/c.py'],[('#INDENTATED\nprint(6 * 7)\n','42\n'),(cattleya('hello world\n'),'hello world\n')],'github.com/justlebadura/cattleyaLang')
