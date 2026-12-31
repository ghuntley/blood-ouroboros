import json
def cocoa(s):
 assert s.endswith('\n') and s.isascii()
 return 'A := '+json.dumps(s[:-1])+'; println A;\n'
wrap={'cocoa':cocoa}
labels={'cocoa':['CoCoA','Original CoCoA-5 integer and polynomial interpreter on CPython WASI']}
controls=[('Use P ::= QQ[x]; F := (2*x+1)^3 - 8*x^3; println deg(F); println LC(F);\n','2\n12\n'),('A := gcd(84,126); println A;\n','42\n'),(cocoa('abc"DE\\r\n42\n'),'abc"DE\\r\n42\n')]
negative='Use P ::= QQ[x]; F := x^3; println deg(G);\n'
def register(reg):
 reg('cocoa','python',['-B','/tools/nova52b/run.py'],controls,'web.mit.edu/cocoa_v5.1.5/CoCoAManual.pdf')
