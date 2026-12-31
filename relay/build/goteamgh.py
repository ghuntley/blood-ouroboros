from goteaml import line
from json import dumps
def kyvera(s):
 assert '"' not in s and '\n' not in line(s)
 return 'use german\nausgabe("'+line(s)+'")\n'
def kursar(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27')
 return "print('"+t+"')\n"
wrap={'kyvera':kyvera,'kursar':kursar}
labels={'kyvera':['Kyvera','iretiola-007/Kyvera'],'kursar':['KursarScript','Infinite-Networker/KursarScript']}
def register(reg):
 for n,f,t in [('kyvera','k','use german\nzahl x -> 42\nausgabe(x)'),('kursar','u','print(6 * 7)')]:
  reg(n,'python',['-B','/tools/goteamgh/'+f+'.py'],[(t,'42\n'),(wrap[n]('a b\n'),'a b\n')],'github.com/'+labels[n][1])
