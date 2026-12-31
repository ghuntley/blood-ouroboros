from json import dumps
def alchemistrs(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn relay(x) { print(x); } relay('+dumps(s,ensure_ascii=False)+');\n'
wrap={'alchemistrs':alchemistrs}
labels={'alchemistrs':['Alchemist (pavanchow)','pavanchow/alchemist']}
def register(reg):
 reg('alchemistrs',"teamrustjp",[],[('fn twice(n) { return n + n; } print(twice(21));', '42\n'), ('fn relay(x) { print(x); } relay("Hi");', 'Hi\n'), ('fn relay(x) { print(x); } relay("a\\nb");', 'a\nb\n')],'github.com/pavanchow/alchemist')
