def openscript(s):
 return 'let relay = "' + s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')+'"; relay;\n'
wrap={'openscript':openscript}
labels={'openscript':['OpenScript','openscript 0.1.0']}
def register(reg):
 reg('openscript','teamrustopens',[],[('18 + 24;', '42'),('let a = 7; let b = a + 6; b + 1;','14'),(openscript('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/openscript-lang/openscript-rs')
