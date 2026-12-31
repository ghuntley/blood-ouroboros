from goteaml import line
from json import dumps
def bcl(s):return 'print '+dumps(line(s),ensure_ascii=False)+'\n'
def deepexpr(s):
 t=line(s)
 return dumps(t[:1],ensure_ascii=False)+' + '+dumps(t[1:],ensure_ascii=False)+'\n'
wrap={'bcl':bcl,'deepexpr':deepexpr}
labels={'bcl':['BCL','wkhere/bcl'],'deepexpr':['expr (Deepnoodle)','deepnoodle-ai/expr']}
def register(reg):
 for n,src in [('bcl','var x = 6\nprint x*7'),('deepexpr','filter([6,7], it>6)[0] * 6')]:
  reg(n,'goteamngr'+n,[],[(src+'\n','42\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+labels[n][1])
