from json import dumps
def whisp(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'whisp':whisp}
labels={'whisp':['Whisp','void3000/whisp']}
def register(reg):
 reg('whisp',"teamrustln",[],[('let x = 6; let y = x * 7; print(y);', '42\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/void3000/whisp')
