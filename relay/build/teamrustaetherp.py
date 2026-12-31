from json import dumps
def aetherprob(s):
 assert s.endswith('\n') and not any(ord(c)<32 and c not in '\t\n' for c in s)
 return 'print('+dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'aetherprob':aetherprob}
labels={'aetherprob':['AETHER (nAlyphon)','nAlyphon/AETHER-Programming-Language']}
def register(reg):
 reg('aetherprob','teamrustaetherp',[],[('let x = 6; print(x*7);','42\n'),('print(sqrt(81.0));','9\n'),('print("Hello\\nA");','Hello\nA\n')],'github.com/nAlyphon/AETHER-Programming-Language')
