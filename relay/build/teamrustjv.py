from json import dumps
def scurry(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'println('+dumps(s,ensure_ascii=False)+');\n'
wrap={'scurry':scurry}
labels={'scurry':['Scurry','dzfrias/scurry']}
def register(reg):
 reg('scurry',"teamrustjv",[],[('decl Answer { exp fn speak(self) { println(42); } } a = Answer(); a.speak();', '42\n'), ('println("Hi");', 'Hi\n'), ('println("a\\nb");', 'a\nb\n')],'github.com/dzfrias/scurry')
