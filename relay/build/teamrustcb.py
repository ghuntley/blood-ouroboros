from json import dumps
def rustleaf(s):
 assert s.endswith('\n') and '${' not in s
 return 'print('+dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'rustleaf':rustleaf}
labels={'rustleaf':['RustLeaf','rustleaf']}
def register(reg):
 reg('rustleaf','teamrustcb',[],[('print(6*7);','42\n'),('print("Hi");','Hi\n')],'github.com/barsae/rustleaf')
