from json import dumps
def dyno(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() { print('+dumps(s,ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+') }\n'
wrap={'dyno':dyno}
labels={'dyno':['Dyno','dyno-lang/dyno']}
def register(reg):
 reg('dyno',"teamrustis",[],[('fn main() { let angle = 30deg + 12deg\n print("{angle to deg}") }', '42.0\n'), ('fn main() { print("Hi") }', 'Hi\n'), ('fn main() { print("a\\nb") }', 'a\nb\n')],'github.com/dyno-lang/dyno')
