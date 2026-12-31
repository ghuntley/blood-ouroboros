from json import dumps
from goteaml import line
def vak(s):
 return 'मुद्रय('+dumps(line(s),ensure_ascii=False)+')।\n'
def roly(s):
 return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
def jpx(s):
 return 'print '+dumps(line(s),ensure_ascii=False)+';\n'
def choobin(s):
 t=line(s)
 assert len(t.splitlines())==1
 return 'say "'+t+'"\n'
wrap={'vak':vak,'roly':roly,'jpx':jpx,'choobin':choobin}
labels={'vak':['Vāk','vidyadheeshp/vak'],'roly':['Roly','Dev-vesper/RolyCore'],'jpx':['JPX','Jpx-lang/Jpx-lang'],'choobin':['Choobin','OnlyParsa/ChoobinV2']}
def register(reg):
 for n,f,t in [('vak','vrun','मुद्रय(6 * 7)।'),('roly','rrun','print(6 * 7)'),('jpx','jrun','print 6 * 7;'),('choobin','chrun','set x = 6\nsay x * 7')]:
  reg(n,'python',['-B','/tools/goteamey/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+labels[n][1])
