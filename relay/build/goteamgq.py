from json import dumps
from goteaml import line
def rudi(s):
 return '(if true '+dumps(line(s),ensure_ascii=False).replace(chr(92)*2+'/',chr(92)*2+chr(92)+'u002f')+' "")\n'
wrap={'rudi':rudi}
labels={'rudi':['Rudi','xrstf/rudi']}
def register(reg):
 reg('rudi','goteamgqrudi',[],[('(set! .foo 21) (+ .foo 21)','42\n'),('(if false 0 42)','42\n'),(rudi('a"b\nc\n'),'a"b\nc\n')],'github.com/xrstf/rudi')
