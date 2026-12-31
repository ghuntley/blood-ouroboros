from goteaml import line
from json import dumps
def sugu(s):
 return 'outln('+dumps(line(s),ensure_ascii=False)+');\n'
wrap={'sugu':sugu}
labels={'sugu':['Sugu','n-yokomachi/sugu']}
def register(reg):
 reg('sugu','goteamgvsugu',[],[('mut x=6; outln(x*7);','42\n'),('for (mut i=1; i<3; i=i+1) { outln(i); }','1\n2\n'),(sugu('a"b\nc{d}\n'),'a"b\nc{d}\n')],'github.com/n-yokomachi/sugu')
