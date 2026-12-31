from json import dumps
def blackwall(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() { print('+dumps(s,ensure_ascii=False)+') }\n'
wrap={'blackwall':blackwall}
labels={'blackwall':['Blackwall','m1nsook/Blackwall']}
def register(reg):
 reg('blackwall',"teamrustlj",[],[('fn main() {\n let x = 6 * 7\n print(f"{x}")\n}', '42\n'), ('fn main() { print("Hi") }', 'Hi\n'), ('fn main() { print("a\\nb") }', 'a\nb\n')],'github.com/m1nsook/Blackwall')
