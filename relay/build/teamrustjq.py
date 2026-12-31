from json import dumps
def palmera(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'let out = '+dumps(s,ensure_ascii=False)+'; print(out);\n'
wrap={'palmera':palmera}
labels={'palmera':['Palmera','thiagoCardoso13/palmera']}
def register(reg):
 reg('palmera',"teamrustjq",[],[('let twice = fn(n: int) -> int { return n * 2; }; print(twice(21));', '42\n'), ('let out = "Hi"; print(out);', 'Hi\n'), ('let out = "a\\nb"; print(out);', 'a\nb\n')],'github.com/thiagoCardoso13/palmera')
