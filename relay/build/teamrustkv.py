from json import dumps
def poolang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'println('+dumps(s,ensure_ascii=False)+');\n'
wrap={'poolang':poolang}
labels={'poolang':['PooLang','shayyz-code/poolang']}
def register(reg):
 reg('poolang',"teamrustkv",[],[('poo answer = 6*7; println(answer);', '42\n'), ('println("Hi");', 'Hi\n'), ('println("a\\nb");', 'a\nb\n')],'github.com/shayyz-code/poolang')
