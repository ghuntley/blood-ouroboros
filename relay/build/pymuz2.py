from goteaml import line
from json import dumps
def velto(s):return 'say '+dumps(line(s),ensure_ascii=False)+'\n'
def zetabasic(s):return 'PRINT '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'velto':velto,'zetabasic':zetabasic}
labels={'velto':['Velto','rishu132024-create/velto'],'zetabasic':['ζ basic','bennaaym/zeta-basic']}
def register(reg):
 for n,f,t in [('velto','vel','x = 6\nsay x * 7'),('zetabasic','zeta','LET x = 6; PRINT x * 7')]:
  extra=('function square(x):\n    return x * x\nsay square(6)\n','36\n') if n=='velto' else ('LET fact = 1; FOR i = 1 TO 5 DO LET fact = fact * i; PRINT fact\n','24\n')
  reg(n,'python',['-B','/tools/pymuz2/'+f+'.py'],[(t,'42\n'),extra,(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
