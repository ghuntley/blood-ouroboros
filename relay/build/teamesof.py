def oui(s):
 assert s.endswith('\n') and all(c not in s for c in ("'",'|','---'))
 return "print||'"+s[:-1]+"'\n"
wrap={'oui':oui}
labels={'oui':['OUI','kerem3338/oui']}
def register(reg):
 reg('oui','python',['-B','/tools/teamesof/main.py'],[("print|'abc'|'hi'",'abc\nhi\n'), ("set-var|'x'|41 --- number++|'x' --- print var|'x'",'42.0\n')],'github.com/kerem3338/oui/tree/6a7599eafa4238caa4c7df8e1a9db68ed9b0f72c')
def literal(s):
 import teamesod
 return teamesod.aergia(s).replace("'",r'\x27')
