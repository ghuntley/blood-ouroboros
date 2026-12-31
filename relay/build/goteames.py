from goteaml import line
import re
def beremiz(s):
 t=line(s)
 assert not re.search(r'\$[0-9]|\\[ntr]',t)
 assert all(not p.endswith(chr(92)) for p in t.split('"'))
 quote='"'+chr(92)+'"" "" string.split drop'
 return '"'+t.split('"')[0]+'"'+''.join(' '+quote+' + "'+part+'" +' for part in t.split('"')[1:])+' show\n'
def mapmini(s):
 t=line(s)
 assert '"' not in s and '\n' not in t and not t.startswith('$')
 return 'print '+('"'+t+'"' if ' ' in t else t)+'\n'
wrap={'mapmini':mapmini,'beremiz':beremiz}
labels={'mapmini':['MiniScript (TheMapotakes)','TheMapotakes/MiniScript'],'beremiz':['Beremiz','AdaiasMagdiel/Beremiz']}
def register(reg):
 reg('mapmini','goteamesmapmini',[],[('multiply x 6 7\nprint $x\n','42\n'),(mapmini('abc\n'),'abc\n')],'github.com/TheMapotakes/MiniScript')
 reg('beremiz','goteamesberemiz',[],[('6 7 * show','42\n'),(beremiz('a"b\n'),'a"b\n')],'github.com/AdaiasMagdiel/Beremiz')
