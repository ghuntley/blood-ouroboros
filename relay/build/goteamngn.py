from goteaml import line
from json import dumps
def jirachi(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace("'",chr(92)+"'")
 return "println('"+t+"')\n"
def jave(s):
 t=line(s)
 assert '\n' not in t and '\r' not in t
 return 'outy seq Foremost<> --> <<nada>> { pront("'+t+'");; give up;; }\n'
wrap={'jave':jave}
labels={'jave':['Jave','asciifaceman/jave']}
def register(reg):
 reg('jave','goteamngnjave',[],[('outy seq Foremost<> --> <<nada>> { allow exact Value 2b=2 6 * 7;; pront(Value);; give up;; }\n','42\n'),(jave('abc\n'),'abc\n')],'github.com/asciifaceman/jave')
