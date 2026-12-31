from goteaml import line
from json import dumps
def jpx(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1]
 t=t.replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27')
 return "print '"+t+"';\n"
def tevas(s):
 assert '"' not in s and '\n' not in line(s)
 return 'println "'+line(s)+'"\n'
wrap={'tevas':tevas}
labels={'tevas':['Tevas','Visual-mov/Tevas-lang']}
def register(reg):
 reg('tevas','python',['-B','/tools/goteamfb/trun.py'],[('println 6 * 7\n','42.0\n'),(tevas('abc\n'),'abc\n')],'github.com/Visual-mov/Tevas-lang')
