from goteaml import line
from json import dumps
def xq(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'034').replace("'",chr(92)+'039')
 return "put('"+t+"')\n"
def reflow(s):
 assert '"' not in s and '\n' not in line(s)
 return 'print("'+line(s)+'")\n'
wrap={'xq':xq,'reflow':reflow}
labels={'xq':['Q (x0ray)','x0ray/q'],'reflow':['reflow','FlorianWoelki/reflow']}
def register(reg):
 for n,tests in [('xq',[('dcl n = 6; put(n*7)','42\n'),('func twice(n) return n*2 end; put(twice(21))','42\n'),(xq('a"b\nc\n'),'a"b\nc\n')]),('reflow',[('let a = 0; while (a < 3) { print(a); a = a + 1; }','0\n1\n2\n'),('print(6*7)','42\n'),(reflow('hello!\n'),'hello!\n')])]:
  reg(n,'goteamgm'+n,[],tests,'github.com/'+labels[n][1])
