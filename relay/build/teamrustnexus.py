from json import dumps
def nexus(s):
 assert s.endswith('\n')
 return 'print '+dumps(s[:-1],ensure_ascii=False)+';\n'
wrap={'nexus':nexus}
labels={'nexus':['Nexus','nexus-lang']}
def register(reg):
 reg('nexus','teamrustnexus',[],[('print 6 * 7;','42\n'),('for i in 1..4 { print i; }','1\n2\n3\n'),(nexus('a"b\nc\n'),'a"b\nc\n')],'codeberg.org/krisvanrens/nexus-lang')
