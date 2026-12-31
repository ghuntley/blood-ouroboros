from json import dumps
def ferrisscript(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn _ready() { print('+dumps(s,ensure_ascii=False)+'); }\n'
wrap={'ferrisscript':ferrisscript}
labels={'ferrisscript':['FerrisScript','dev-parkins/FerrisScript']}
def register(reg):
 reg('ferrisscript',"teamrustjj",[],[('fn _ready() { if 6 * 7 == 42 { print("yes"); } }', 'yes\n'), ('fn _ready() { print("Hi"); }', 'Hi\n'), ('fn _ready() { print("a\\nb"); }', 'a\nb\n')],'github.com/dev-parkins/FerrisScript')
