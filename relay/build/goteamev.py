from json import dumps
from goteaml import line
def talon(s):
 return 'print('+dumps(line(s),ensure_ascii=True)+')\n'
def babalang(s):
 return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
wrap={'talon':talon,'babalang':babalang}
labels={'talon':['Talon','MystPi/talon'],'babalang':['Baba-lang','dangduomg/baba-lang']}
def register(reg):
 reg('talon','python',['-B','/tools/goteamev/trun.py'],[('print(6 * 7)','42\n'),(talon('a"b\nc\n'),'a"b\nc\n')],'github.com/MystPi/talon')
 reg('babalang','python',['-B','/tools/goteamev/brun.py'],[('print(6 * 7);','42\n'),(babalang('a"b\nc\n'),'a"b\nc\n')],'github.com/dangduomg/baba-lang')
