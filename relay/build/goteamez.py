from goteaml import line
from json import dumps
def rattled(s):
 from goteamew import rattled as original
 t=line(original(s))
 if '+' in t:
  assert '~rP~' not in t
  t=t.replace('+','~rP~')+'.replace("~rP~",chr(43))'
 return t+'\n'
def aetherscript(s):
 t=line(s)
 assert len(t.splitlines())==1 and '+' not in t
 return 'proclaim "'+t+'"\n'
def gladlang(s):return 'PRINTLN '+dumps(line(s),ensure_ascii=False)+'\n'
def easyscript(s):return 'log('+dumps(line(s),ensure_ascii=False)+')\n'
def ezy(s):return 'say '+dumps(line(s),ensure_ascii=False).replace('{',chr(92)+'{')+'\n'
wrap={'aetherscript':aetherscript,'gladlang':gladlang,'easyscript':easyscript,'ezy':ezy}
labels={'aetherscript':['AetherScript','kaijumoto87/AetherScript'],'gladlang':['GladLang','juberuu/gladlang'],'easyscript':['EasyScript','rhulha/EasyScript'],'ezy':['Ezy','SinghCod3r/ezy']}
def register(reg):
 for n,f,t,expected in [('aetherscript','arun','let label = "hello"\nproclaim label + " world"','hello world\n'),('gladlang','grun','PRINTLN 6 * 7','42\n'),('easyscript','erun','log(6 * 7)','42\n'),('ezy','zrun','say 6 * 7','42\n')]:
  reg(n,'python',['-B','/tools/goteamez/'+f+'.py'],[(t,expected),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+labels[n][1])
