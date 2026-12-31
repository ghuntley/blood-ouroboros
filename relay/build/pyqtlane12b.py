import json
def cheddar(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+';\n'
wrap={'cheddar':cheddar}
labels={'cheddar':['Cheddar','Independent Cheddar expression subset / CPython WASI']}
def register(reg):
 s="a\"'\\b\ncd\n"
 reg('cheddar','python',['-B','/tools/pyqtlane12b/cheddarrun.py'],[('print "8 root 3=" + String::(8 root 3);\n','8 root 3=2\n'),('let x := 16 log 2; print 2 + x * 10;\n','42\n'),('print "ABC"[-1]; print "abc" has "bc";\n','C\ntrue\n'),(cheddar(s),s)],'github.com/cheddar-lang/Cheddar/tree/ab4b5ebea9c9acc2810b307f5cee1a0d48e358f1')
