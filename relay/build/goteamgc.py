from goteaml import line
from json import dumps
def sense(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
def lumen(s):return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
wrap={'sensepy':sense,'lumenship':lumen}
labels={'sensepy':['Sense','yashram96/sense-src'],'lumenship':['Lumen (TheOne-ship)','TheOne-ship/Lumen-interpreter']}
def register(reg):
 for n,f,t,r in [('sensepy','s','print((2 + 4) * 7)','42'),('lumenship','l','fn twice(f, x) { return f(f(x)); } print(twice(fn (n) { return n * 3; }, 2));','18')]:
  reg(n,'python',['-B','/tools/goteamgc/'+f+'.py'],[(t,r+'\n'),(wrap[n]('a"bc\n'),'a"bc\n')],'github.com/'+labels[n][1])

def putney(s):
 # Putney expands the next program's backslashes in stages, keeping
 # the outer interpreters from repeatedly escaping the same characters.
 t=line(s)
 keys=['~PN'+str(i)+'~' for i in range(18)]
 assert all(k not in t for k in keys)
 undo=[]
 for c,k in [('"','~PQ~'),("'",'~PA~'),(chr(92),keys[0])]:
  assert k not in t
  if c in t:
   t=t.replace(c,k)
   undo.append((k,'chr('+str(ord(c))+')'))
 for a,b in zip(keys,keys[1:]):
  if a+a not in t:break
  t=t.replace(a+a,b)
  undo.append((b,"'"+a+a+"'"))
 t="'"+t.replace('\n',chr(92)+'n')+"'"
 for k,v in reversed(undo):
  t="join("+v+",split("+t+",'"+k+"'))"
 return 'say('+t+')\n'
