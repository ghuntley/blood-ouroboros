import json
def definition(s):
 assert s.endswith('\n') and s.isascii()
 return 'def main(): print('+json.dumps(s[:-1])+');\n'
wrap={'definition':definition}
labels={'definition':['Definition','Restricted function scopes and run statements / CPython WASI']}
negative=('x=5\ndef m():dont(x) print(x);','disabled variable')
def register(reg):
 reg('definition','python',['-B','/tools/pulse13d/definition.py'],[
 ('def main(): x=7 print(x);\ndef second():do(x, main) print(x*6);\nrun(main,second)','7\n42\n'),
 ('x=3\ndef show(y:int):print(x+y);\nrun(show(2),show(4))','5\n7\n'),
 ('def one(): print(1);\ndef two(): print(2);','2\n'),
 (definition('Hello, world!\n'),'Hello, world!\n')
 ],'esolangs.org/w/index.php?title=Definition&oldid=206098')
