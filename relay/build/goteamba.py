from json import dumps
from goteaml import line
def lito(s):
 return "println('"+dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'u0022').replace("'",chr(92)+'u0027')+"')\n"
def moon(s):
 assert '"' not in s
 return 'println("'+line(s)+'")\n'
wrap={'moonshot':moon}
labels={'moonshot':['MoonShot','m-o/MoonShot']}
def register(reg):reg('moonshot','goteambamoonshot',[],[('println(6*7)','42\n'),(moon('abc\n'),'abc\n')],'github.com/m-o/MoonShot')
