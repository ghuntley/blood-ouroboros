from json import dumps
def keel(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'keel':keel}
labels={'keel':['Keel','keerthishree20/keel']}
def register(reg):
 reg('keel','python',['-B','/tools/pyilr/run.py'],[('fn make(x) { return fn(y) { return x*y; }; } let f = make(6); print(f(7));','42\n'),(keel('a"b\nc\n'),'a"b\nc\n')],'github.com/keerthishree20/keel')
