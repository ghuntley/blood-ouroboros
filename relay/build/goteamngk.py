from goteaml import line
from json import dumps
def gad(s):return 'println('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'gad':gad}
labels={'gad':['Gad','gad-lang/gad']}
def register(reg):
 reg('gad','goteamngkgad',[],[('println([x*6 for x in [7]][0])\n','42\n'),(gad('a\nb\n'),'a\nb\n')],'github.com/gad-lang/gad')
