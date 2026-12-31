def literal(s):
 assert s.endswith('\n')
 return 'print("'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'")\n'
def cosmo(s):
 return "let payload = "+literal(s)[6:-2]+"\nprint(payload)\n"
wrap={"cosmo":cosmo,"quanto":literal}
labels={'cosmo':['Cosmo','CPunch/Cosmo'],'quanto':['QuantoScript','PySudo/QuantoScript']}
def register(reg):
 esc=(literal('a"b\nc\\d\n'),'a"b\nc\\d\n')
 reg('cosmo','cmoricosmo',[],[('local func sq(x)\n return x*x\nend\nprint(sq(8))\n','64\n'),('print(7*6)\n','42\n'),esc],'github.com/CPunch/Cosmo')
 reg('quanto','cmoriquanto',[],[('double = fn(x) -> x * 2\nprint(double(5))\n','10\n'),('print(7*6)\n','42\n'),esc],'github.com/PySudo/QuantoScript')
