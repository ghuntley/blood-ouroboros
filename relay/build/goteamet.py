from json import dumps
from goteaml import line
def minirag(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'minirag':minirag}
labels={'minirag':['Mini (Rågstad)','mini-lang/mini-lang']}
def register(reg):
 reg('minirag','python',['-B','/tools/goteamet/mini.py'],[('print(6 * 7)','42\n'),(minirag('a"b\nc\n'),'a"b\nc\n')],'github.com/mini-lang/mini-lang')
