from goteaml import line
from json import dumps
def praxis(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
def novalang(s):return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
wrap={'praxis':praxis,'novalang':novalang}
labels={'praxis':['Praxis','iamthetwodigiter/praxis'],'novalang':['NovaLang','Niti741/NovaLang']}
def register(reg):
 for n,f,t in [('praxis','p','n = 6\nprint(n*7)'),('novalang','n','let n = 6; while(n < 42){ n = n + 6; } print(n);')]:
  reg(n,'python',['-B','/tools/goteamfs/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
