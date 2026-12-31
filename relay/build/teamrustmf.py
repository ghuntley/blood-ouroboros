from json import dumps
def vishlang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'वद('+dumps(s,ensure_ascii=False)+');\n'
wrap={'vishlang':vishlang}
labels={'vishlang':['VISH (Vedic)','visheshsanghvi112/vishesh-coding-language']}
def register(reg):
 reg('vishlang',"teamrustmf",[],[('वद(६ * ७);', '४२\n'), ('वद("Hi");', 'Hi\n'), ('वद("a\\nb");', 'a\nb\n')],'github.com/visheshsanghvi112/vishesh-coding-language')
