from goteaml import line
from json import dumps
def sup(s):
 assert '\n' not in line(s)
 return 'sup\nprint '+dumps(line(s),ensure_ascii=False)+'\nbye\n'
wrap={'sup':sup}
labels={'sup':['Sup','Karthikprasadm/Sup']}
def register(reg):
 reg('sup','python',['-B','/tools/goteamfw/s.py'],[('sup\nset x to multiply 6 and 7\nprint x\nbye','42\n'),(sup('a"b\n'),'a"b\n')],'github.com/Karthikprasadm/Sup')
 reg('danilium','python',['-B','/tools/goteamfw/d.py'],[('n = 6\nrun(n * 7)','42\n'),(danilium('a"b\n'),'a"b\n')],'github.com/danilakharkin/danilium')
 reg('humanlang','python',['-B','/tools/goteamfw/h.py'],[('set y to 6\nprint y * 7','42\n'),(human('a"b\n'),'a"b\n')],'github.com/kieltech75-hue/Human')

def danilium(s):return 'run('+dumps(line(s),ensure_ascii=False)+')\n'
def human(s):
 t=line(s)
 # Encode runs of backslashes in pairs and expand inside the Human VM.
 keys=['~HU'+str(i)+'~' for i in range(15)]
 assert all(k not in t for k in keys)
 t=t.replace(chr(92),keys[0])
 undo=[]
 if keys[0] in t:undo.append((keys[0],chr(92)))
 for a,b in zip(keys,keys[1:]):
  if a+a not in t:break
  t=t.replace(a+a,b)
  undo.append((b,a+a))
 for old,new in [('"','~HQ~'),("'",'~HA~')]:
  assert new not in t
  if old in t:
   t=t.replace(old,new)
   undo.append((new,old))
 return 'print '+dumps(t,ensure_ascii=False)+''.join('.replace('+dumps(k)+','+dumps(v)+')' for k,v in reversed(undo))+'\n'
wrap.update(danilium=danilium,humanlang=human)
labels.update(danilium=['Danilium','danilakharkin/danilium'],humanlang=['Human','kieltech75-hue/Human'])
