from json import dumps
def lattice(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() -> Int { print('+dumps(s,ensure_ascii=False)+') return 0 }\n'
wrap={'lattice':lattice}
labels={'lattice':['Lattice','Vibecodeuser/Lattice']}
def register(reg):
 reg('lattice',"teamrustjd",[],[('fn main() -> Int { let n = 40 let add = fn(x: Int) -> Int { return x + n } print(add(2)) return 0 }', '42\n'), ('fn main() -> Int { print("Hi") return 0 }', 'Hi\n'), ('fn main() -> Int { print("a\\nb") return 0 }', 'a\nb\n')],'github.com/Vibecodeuser/Lattice')
