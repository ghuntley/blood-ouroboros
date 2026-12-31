from json import dumps
def pluto(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'pluto':pluto}
labels={'pluto':['Pluto','mi66mc/pluto']}
def register(reg):
 reg('pluto',"teamrustip",[],[('((n) -> print(n * 7))(6);', '42\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/mi66mc/pluto')
