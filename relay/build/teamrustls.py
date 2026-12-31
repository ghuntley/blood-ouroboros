from json import dumps
def slothlang(s):
 assert s.endswith(' ')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'slothlang':slothlang}
labels={'slothlang':['Sloth','cactusBalll/sloth-lang']}
def register(reg):
 reg('slothlang',"teamrustls",[],[('var x=6; print(x,7,x*7);', '6 7 42 '), ('print("Hi");', 'Hi '), ('print("a\\nb");', 'a\nb ')],'github.com/cactusBalll/sloth-lang')
