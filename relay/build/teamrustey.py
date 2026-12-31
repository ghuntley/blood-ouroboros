from json import dumps
def newscript(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'import("std").println('+dumps(s,ensure_ascii=False)+');\n'
wrap={'newscript':newscript}
labels={'newscript':['NewScript','ChandruSu/nscript']}
def register(reg):
 reg('newscript',"teamrustey",[],[('import("std").println(6*7);', '42\n'), ('import("std").println("Hi");', 'Hi\n'), ('import("std").println("a\\nb");', 'a\nb\n')],'github.com/ChandruSu/nscript')
