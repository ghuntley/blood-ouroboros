import json
def vexel(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False).replace('$',r'\$')+'\n'
wrap={'vexel':vexel}
labels={'vexel':['Vexel','stuncs69/vexel']}
def register(reg):
 reg('vexel','teamrustuzvexel',[],[('print 6 * 7\n','42\n'),('function greet(name) start\n print "Hello ${name}"\nend\ngreet("Vexel")\n','Hello Vexel\n'),('print "A\\nB"\n','A\nB\n')],'github.com/stuncs69/vexel')
