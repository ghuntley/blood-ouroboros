def kasm(s):
 assert s.endswith('\n')
 text=s[:-1].replace(chr(92),chr(92)*2).replace('"',chr(92)+'"').replace('\n',r'\n').replace('\r',r'\r').replace('\t',r'\t')
 return '.chunk "main"\n.const Str "'+text+'"\nConst 0\nHalt\n'
wrap={'kasm':kasm}
labels={'kasm':['KASM (Koma)','romishalom/koma']}
def register(reg):
 reg('kasm','teamrustkoma',[],[('.chunk "add"\n.const Int 18\n.const Int 24\n\nConst 0\nConst 1\nAdd\n; Expected result: `Int(42)`\n\nHalt','42\n'),('.chunk "test"\n.const Int 8\n.const Int 3\nConst 0\nConst 1\nMul\nHalt\n','24\n'),(kasm('Hi "foo"\nπ\n'),'Hi "foo"\nπ\n')],'github.com/romishalom/koma')
