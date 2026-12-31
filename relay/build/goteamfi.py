from goteaml import line
from json import dumps
def hexlang(s):
 t=line(s)
 assert '\n' not in t
 return 'say "'+t+'"\n'
def waterfall(s):
 t=line(s)
 assert not any(c in t for c in ('"','#','//',chr(92),'\n'))
 return 'print("'+t+'");\n'
def rattled(s):
 from goteamfa import rattled as original
 t=line(original(s))
 if '#' in t:
  assert '~rH~' not in t
  t=t.replace('#','~rH~')+".replace('~rH~',chr(35))"
 return t+'\n'
def mar(s):
 t=line(s)
 assert chr(92) not in t
 sep='" + '+chr(39)+'"'+chr(39)+' + "'
 return 'print("'+sep.join(t.split('"'))+'")\n'
def muni(s):
 from goteamfe import muni as original
 return original(s).replace('+',chr(92)+'u002b')
wrap={'hexcodepy':hexlang,'waterfall':waterfall}
labels={'hexcodepy':['HexLang (HexCodeLang)','HexCodeLang/hexlang'],'waterfall':['Waterfall','Emerson-02/waterfall-lang']}
def register(reg):
 for n,f,t in [('hexcodepy','xrun',"let's make a number called n = 6 * 7\nsay n"),('waterfall','wrun','print(6 * 7);')]:
  reg(n,'python',['-B','/tools/goteamfi/'+f+'.py'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
