from json import dumps
def aether(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() -> void { println('+dumps(s,ensure_ascii=False)+'); }\n'
wrap={'aether':aether}
labels={'aether':['Aether','tanikshanand/aether-lang']}
def register(reg):
 reg('aether',"teamrustlc",[],[('fn add(a:int,b:int) -> int {return a+b;} fn main() -> void { println(add(40,2)); }', '42\n'), ('fn main() -> void { println("Hi"); }', 'Hi\n'), ('fn main() -> void { println("a\\nb"); }', 'a\nb\n')],'github.com/tanikshanand/aether-lang')
