from json import dumps
def paijorot(s):
 assert s.endswith('\n')
 return 'yap '+dumps(s[:-1],ensure_ascii=False)+';\n'
wrap={'paijorot':paijorot}
labels={'paijorot':['Paijorot','lordpaijo/paijorot']}
def register(reg):
 reg('paijorot','teamrustpaijo',[],[('hawk multiply(a, b) tuah a * b; yap multiply(6,7);','42\n'),('ts a pmo 9; yap a;', '9\n'),(paijorot('a"b\nc\n'),'a"b\nc\n')],'github.com/lordpaijo/paijorot')
