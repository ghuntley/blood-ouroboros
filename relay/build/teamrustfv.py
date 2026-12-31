from json import dumps
def croco(s):
 assert '\\' not in s and s.endswith('\n')
 return 'fn main() { println('+'"'+s[:-1].replace('"','\\"')+'"'+') }'
wrap={'croco':croco}
labels={'croco':['Croco','truelossless/crocolang']}
def register(reg):
 reg('croco','teamrustfv',[],[('fn main() { if 6 * 7 == 42 { println("yes") } }','yes\n'),('fn main() { println("a" + "b") }','ab\n'),('fn main() { println("a\\"b") }','a"b\n')],'github.com/truelossless/crocolang')
