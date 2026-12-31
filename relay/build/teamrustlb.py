from json import dumps
def vyro(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'vyro':vyro}
labels={'vyro':['Vyro','Gaurav06120714/VyroLang']}
def register(reg):
 reg('vyro',"teamrustlb",[],[('func mul(n) {return n*7}\nprint(mul(6))', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/Gaurav06120714/VyroLang')
