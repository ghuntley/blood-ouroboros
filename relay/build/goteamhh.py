from goteaml import line
from json import dumps
def vericode(s):
 return 'print '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'vericode':vericode}
labels={'vericode':['VeriCode','Rohtihjain/Vericode']}
def register(reg):
 reg('vericode','goteamhhvericode',[],[('let a = 6\nprint a*7','42\n'),('print "ab" + "cd"','abcd\n'),(vericode('a"b\nc\n'),'a"b\nc\n')],'github.com/Rohtihjain/Vericode')
