import json
def peep(s):
 assert s.endswith('\n')
 return '{print('+json.dumps(s[:-1],ensure_ascii=False)+');}\n'
wrap={'peep':peep}
labels={'peep':['Peep','marethyu/peep']}
def register(reg):
 reg('peep','python',['-B','/tools/teamesoza/main.py'],[('{print(39+3);}', '42\n'),(peep('Hello World!\n'),'Hello World!\n'),(peep('a"b\n'),'a"b\n')],'github.com/marethyu/peep/tree/4a5c3e15998b9ecf5743856cf07fa310feb380ee')
import teamesov
def aurakira(s):
 x=s
 ops=[]
 for marker,token,expr in [('Q','\\'*256,r'"\\"*256'),('Z','\\',r'"\\"'),('~j','"',r'"\""'),('~k',"'",'"\'"')]:
  if token not in x:continue
  assert marker not in x
  x=x.replace(token,marker)
  ops.append((marker,expr))
 value=teamesov.aurakira(x)[5:-2]
 for marker,expr in ops:
  value='swap('+value+',"'+marker+'",'+expr+')'
 return 'cook('+value+')\n'
