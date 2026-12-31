def stackred(s):
 assert s.endswith('\n') and s.split()==[s[:-1]]
 return 'push '+s+'out 0\n'
wrap={'stackred':stackred}
labels={'stackred':['Stackscript (Redwars22)','Redwars22/stackscript']}
def register(reg):
 reg('stackred','python',['-B','/tools/teamesoyj/main.py'],[('push 39\npush 3\nsumall\n','42\n'),('push a\npush a\nequ 0 1\n','true\n')],'github.com/Redwars22/stackscript/tree/55608ce69f9d20b871d9c7ff4462f7aa0bc4e8b2')
import teamesov
def aurakira(s):
 x=s
 ops=[]
 for marker,token,expr in [('Q','\\'*32,r'"\\"*32'),('Z','\\',r'"\\"'),('~j','"',r'"\""'),('~k',"'",'"\'"')]:
  if token not in x:continue
  assert marker not in x
  x=x.replace(token,marker)
  ops.append((marker,expr))
 value=teamesov.aurakira(x)[5:-2]
 for marker,expr in ops:
  value='swap('+value+',"'+marker+'",'+expr+')'
 return 'cook('+value+')\n'
