from json import dumps
def simplepl(s):
 return 'print '+dumps(s,ensure_ascii=False)+';\n'
wrap={'simplepl':simplepl}
labels={'simplepl':['Simple Programming Language','ranon-rat/simple-programming-language']}
def register(reg):
 reg('simplepl',"teamrustfh",[],[('print 6*7;', '42'), ('print "Hi";', 'Hi'), ('print "a\\nb";', 'a\nb')],'github.com/ranon-rat/simple-programming-language')
