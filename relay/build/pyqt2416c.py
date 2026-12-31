import json
def tinyatom(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'tinyatom':tinyatom}
labels={'tinyatom':['TinyLang Atom','Nothing-Byte228/tinylang']}
def register(reg):
 reg('tinyatom','python',['-B','/tools/pyqt2416c/tinyatom.py'],[('x = 41; x++; print(x);','42\n'),('function add(a): { return a + 9; } print(add(8));','17\n'),(tinyatom('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/Nothing-Byte228/tinylang')
