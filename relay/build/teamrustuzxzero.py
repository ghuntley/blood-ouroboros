import json
def xzero(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'xzero':xzero}
labels={'xzero':['Zero (Xero-Team)','Xero-Team/Zero-Compiler-OLD']}
def register(reg):
 reg('xzero','teamrustuzxzero',[],[('print(6*7);','42\n'),('let x: int = 7; print(x + 2);','9\n'),('print("Hi");','Hi\n')],'github.com/Xero-Team/Zero-Compiler-OLD')
