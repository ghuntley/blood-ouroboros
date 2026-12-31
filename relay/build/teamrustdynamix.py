def dyna7(s):
 assert s.isascii() and s.endswith('\n') and s.count('"')<120
 return 'print "'+s[:-1].replace('"', '''"+('!'+1)+"''')+'";\n'
wrap={'dyna7':dyna7}
labels={'dyna7':['Dynamix','Jshuk-7/dynamix']}
def register(reg):
 reg('dyna7','teamrustdynamix',[],[('print 6*7;','42\n'),("print 'a'+1;",'b\n'),('print 4_2;','42\n'),('''print "abc"+('!'+1)+"def";''','abc"def\n')],'github.com/Jshuk-7/dynamix')
