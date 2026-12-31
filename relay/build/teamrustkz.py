from json import dumps
def arcscript(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'var result = println('+dumps(s,ensure_ascii=False)+');\n'
wrap={'arcscript':arcscript}
labels={'arcscript':['ArcScript','vasileiospetropoulos/ArcScript']}
def register(reg):
 reg('arcscript',"teamrustkz",[],[('func add(a,b): int: {return a+b;} end var result = println(add(40,2));', '42\n'), ('var result = println("Hi");', 'Hi\n'), ('var result = println("a\\nb");', 'a\nb\n')],'github.com/vasileiospetropoulos/ArcScript')
