from json import dumps
def belsk2(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'prinb('+dumps(s,ensure_ascii=False)+');\n'
wrap={'belsk2':belsk2}
labels={'belsk2':['belsk2','ilpetrikov/belsk2-lang']}
def register(reg):
 reg('belsk2',"teamrustin",[],[('fn times(n: bel): bel { return n * 7; } prinb(times(6));', '42\n'), ('prinb("Hi");', 'Hi\n'), ('prinb("a\\nb");', 'a\nb\n')],'github.com/ilpetrikov/belsk2-lang')
