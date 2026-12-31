from json import dumps
def whispem(s):
 assert s.endswith('\n')
 return 'print '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'whispem':whispem}
labels={'whispem':['Whispem','whispem/whispem-lang']}
def register(reg):
 reg('whispem','teamrustuzwhispem',[],[('print 6 * 7','42\n'),('let a = 7\nprint a + 2','9\n'),('print "Hi"','Hi\n')],'github.com/whispem/whispem-lang')
