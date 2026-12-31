from goteaml import line
from json import dumps
def muni(s):
 t=dumps(line(s),ensure_ascii=True)[1:-1].replace(chr(92)+'"',chr(92)+'u0022')
 return 'print("'+t+'");\n'
def basalt(s):
 t=line(s)
 assert chr(92) not in t
 separator='" . "'+chr(92)+'"" split_chars drop drop . "'
 return '"'+separator.join(t.split('"'))+'" print\n'
wrap={'basalt':basalt,'muni':muni}
labels={'basalt':['Basalt','oberhalsi/basalt'],'muni':['Muni','azure-blondon/Muni-Interpreter']}
def register(reg):
 for n,f,t in [('basalt','brun','6 7 * print'),('muni','mrun','print(6 * 7);')]:
  reg(n,'python',['-B','/tools/goteamfe/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+labels[n][1])
