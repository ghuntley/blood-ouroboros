def dilaria(s):
 assert s.endswith('\n')
 return 'print "'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'";\n'
wrap={'dilaria':dilaria}
labels={'dilaria':['Dilaria','Noratrieb/dilaria']}
def register(reg):
 reg('dilaria','teamrustdj',[],[('print 6*7;','42\n'),('print "Hi";','Hi\n'),('print "a\\"b";','a"b\n')],'github.com/Noratrieb/dilaria')
