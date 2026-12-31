from json import dumps
def rux(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'app Relay { fn main() { print('+dumps(s,ensure_ascii=False)+') } }\n'
wrap={'rux':rux}
labels={'rux':['RUX','ebercamargo/rux']}
def register(reg):
 reg('rux',"teamrustlf",[],[('app Relay { fn main() { let x = 6\nprint(x * 7) } }', '42\n'), ('app Relay { fn main() { print("Hi") } }', 'Hi\n'), ('app Relay { fn main() { print("a\\nb") } }', 'a\nb\n')],'github.com/ebercamargo/rux')
