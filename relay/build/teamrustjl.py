from json import dumps
def jian(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() -> Int uses [Console] { Console.println('+dumps(s,ensure_ascii=False)+'); return 0; }\n'
wrap={'jian':jian}
labels={'jian':['Jian','moulo1982Google/JianLv']}
def register(reg):
 reg('jian',"teamrustjl",[],[('fn main() -> Int uses [Console] { if 6 * 7 == 42 { Console.println("yes"); } return 0; }', 'yes\n'), ('fn main() -> Int uses [Console] { Console.println("Hi"); return 0; }', 'Hi\n'), ('fn main() -> Int uses [Console] { Console.println("a\\nb"); return 0; }', 'a\nb\n')],'github.com/moulo1982Google/JianLv')
