from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def putney(s):return 'say('+q(s)+')\n'
def bananaplus(s):return 'print('+q(s)+')\n'
def farr(s):return 'println('+q(s)+');\n'
wrap={'putney':putney,'bananaplus':bananaplus,'farr':farr}
labels={'putney':['Putney','N0X7N8/Putney'],'bananaplus':['BananaPlus','ImBonana/BananaPlus'],'farr':['Farr','sheikhartin/farr']}
def register(reg):
 for n,f,t in [('putney','p','let число = 6\nsay(число*7)'),('bananaplus','b','let a = 6\nprint(a*7)'),('farr','f','println((* 6 7));')]:
  reg(n,'python',['-B','/tools/goteamfv/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"bc\n'),'a"bc\n')],'github.com/'+labels[n][1])
