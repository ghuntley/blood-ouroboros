from json import dumps
from goteaml import line
def lango(s):
 t=dumps(line(s),ensure_ascii=False)
 return 'print '+t.replace('$'+'{','$" + "{')+';\n'
wrap={'lango':lango}
labels={'lango':['Lango','87nehal/Lango']}
def register(reg):
 reg('lango','goteamngolango',[],[('var xs = [6, 7]; print xs[0]*xs[1];\n','42\n'),(lango('a\nb\n'),'a\nb\n')],'github.com/87nehal/Lango')
def silver(s):
 import goteamngg
 return ''.join(c if c.isascii() else ''.join(chr(92)+'x%02x'%b for b in c.encode()) for c in goteamngg.silver(s))
