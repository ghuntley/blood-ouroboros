from goteaml import line
from json import dumps
def liss(s):
 return '(println '+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'liss':liss}
labels={'liss':['Liss','osdrv/liss-go']}
def register(reg):
 reg('liss','goteamngiliss',[],[('(println (* 6 7))\n','42\n'),(liss('a\nb\n'),'a\nb\n')],'github.com/osdrv/liss-go')
