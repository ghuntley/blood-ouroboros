from json import dumps
def jstar(s):
 assert s.endswith('\n')
 return 'var text = '+dumps(s[:-1],ensure_ascii=False)+'\nprint(text)\n'
def dictu(s):
 assert s.endswith('\n')
 return 'var text = '+dumps(s[:-1],ensure_ascii=False)+';\nprint(text);\n'
wrap={'jstar':jstar,'dictu':dictu}
labels={'jstar':['J*','bamless/jstar'],'dictu':['Dictu','dictu-lang/Dictu']}
def register(reg):
 reg('jstar','cmordjstar',[],[('fun sq(x)\nreturn x*x\nend\nprint(sq(8))\n','64\n'),('var x = 6\nprint(x*7)\n','42\n'),(jstar('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/bamless/jstar')
 reg('dictu','cmorddictu',[],[('def sq(x){return x*x;}\nprint(sq(8));\n','64\n'),('var x = 6;\nprint(x*7);\n','42\n'),(dictu('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/dictu-lang/Dictu')
