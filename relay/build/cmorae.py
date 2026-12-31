def hammer(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'print "'+t+'";\n'
wrap={'hammer':hammer}
labels={'hammer':['Hammer','michalwa/chammer']}
def register(reg):
 reg('hammer','cmoraehammer',[],[('print (6 * 7);\n','42\n'),('let x = 5; print (x + 3);\n','8\n'),(hammer('a"b\nc\\d\\\n'),'a"b\nc\\d\\\n')],'github.com/michalwa/chammer')
