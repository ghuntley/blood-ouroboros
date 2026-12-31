from json import dumps
def qwqlang(s):
 assert s.startswith('"') and s.endswith('"\n')
 return 'print('+dumps(s[1:-2],ensure_ascii=False)+');\n'
wrap={'qwqlang':qwqlang}
labels={'qwqlang':['QwQlang','0xA672/qwqlang']}
def register(reg):
 reg('qwqlang','teamrustfe',[],[('print(6*7);','42\n'),('print("Hi");','"Hi"\n'),('print("a\\nb");','"a\nb"\n')],'github.com/0xA672/qwqlang')
