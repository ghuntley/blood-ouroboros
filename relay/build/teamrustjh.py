from json import dumps
def askane(s):
 return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'askane':askane}
labels={'askane':['Askane','askane-co/askane']}
def register(reg):
 reg('askane',"teamrustjh",[],[('print(6 |> _ * 7);', '42'), ('print("Hi");', 'Hi'), ('print("a\\nb");', 'a\nb')],'github.com/askane-co/askane')
