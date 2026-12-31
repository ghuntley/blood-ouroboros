def grid(commands):
 return '#A.\n@width '+str(2+len(commands))+'\n@height 1\n(1,1):START\n'+''.join('('+str(i+2)+',1):PRINT '+arg+'\n' for i,arg in enumerate(commands))
def gridscript(s):
 assert "'" not in s and s.endswith('\n')
 commands=[]
 for line in s[:-1].split('\n'):
  if line:commands.append("'"+line+"'")
  commands.append('NEWLINE')
 return grid(commands)
wrap={'gridscript':gridscript}
labels={'gridscript':['GridScript','Not-TNB/gridscript']}
def register(reg):
 reg('gridscript','teamrustfm',[],[(grid(['42']),'42'),(grid(["'Hello World'"]),'Hello World'),(grid(["'a'",'NEWLINE',"'b'"]),'a\nb')],'github.com/Not-TNB/gridscript')
