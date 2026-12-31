from json import dumps
def bobthebuilder(s):
 assert s.startswith('import ') and s.endswith('\n')
 return 'APPEND import '+dumps(s[6:-1],ensure_ascii=False)+' -> result\nPRINT result\n'
wrap={'bobthebuilder':bobthebuilder}
labels={'bobthebuilder':['Bob the Builder','shaneish/bob']}
def register(reg):
 reg('bobthebuilder','teamrustfg',[],[('APPEND foo "bar" -> result\nPRINT result\n','foobar\n'),('PRINT "Hi"','Hi\n'),('PRINT "a\\nb"','a\nb\n')],'github.com/shaneish/bob')
