from json import dumps
def anole(s):
 return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'anole':anole}
labels={'anole':['Anole','anole-lang/anole']}
def register(reg):
 reg('anole',"teamrustif",[],[('print((@(x) { return x * 7; })(6));', '42'), ('print("Hi");', 'Hi'), ('print("a\\nb");', 'a\nb')],'github.com/anole-lang/anole')
