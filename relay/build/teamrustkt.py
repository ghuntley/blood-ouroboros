from json import dumps
def felys(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main(args) { std::io::print('+dumps(s,ensure_ascii=False)+') }\n'
wrap={'felys':felys}
labels={'felys':['Felys','project-felys/felys-lang']}
def register(reg):
 reg('felys',"teamrustkt",[],[('fn main(args) { std::io::print(6*7) }', '42\n'), ('fn main(args) { std::io::print("Hi") }', 'Hi\n'), ('fn main(args) { std::io::print("a\\nb") }', 'a\nb\n')],'github.com/project-felys/felys-lang')
