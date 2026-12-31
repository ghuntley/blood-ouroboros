from json import dumps
def line(s):
 assert s.endswith('\n') and not any(c in s for c in '\r\b\f')
 return dumps(s[:-1],ensure_ascii=False)
def aurora(s):return 'print('+line(s)+');\n'
def bondan(s):return 'print('+line(s).replace('{','{{').replace('}','}}')+')\n'
wrap={'aurora':aurora,'bondan':bondan}
labels={'aurora':['Aurora','JatanMehta19/Aurora'],'bondan':['Bondan','moein09810981/bondan']}
def register(reg):
 for n,x,y in [('aurora','Int n = 6; print(n * 7);','print(2 + 3);'),('bondan','let n = 6\nprint(n * 7)','print(2 + 3)')]:
  reg(n,'python',['-B','/tools/pyad3/'+n+'/run.py'],[(x,'42\n'),(y,'5\n'),(wrap[n]('single \' and "double"\nnext line\n'),'single \' and "double"\nnext line\n')],'github.com/'+labels[n][1])
