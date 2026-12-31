from json import dumps
def embercall(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'embercall':embercall}
labels={'embercall':['Embercall','VideoGameOutlaw/embercall']}
def register(reg):
 reg('embercall',"teamrustfx",[],[('print(6*7);', '42\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/VideoGameOutlaw/embercall')
