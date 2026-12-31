from json import dumps
def questicle(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'questicle':questicle}
labels={'questicle':['Questicle','questicle/questicle']}
def register(reg):
 reg('questicle',"teamrustgn",[],[('let bag: list<string> = ["potion","herb"]; print(pop(bag));', 'herb\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/questicle/questicle')
