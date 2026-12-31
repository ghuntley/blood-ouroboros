from json import dumps
def natrix(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fun main(args) { print('+dumps(s,ensure_ascii=False)+'); }\n'
wrap={'natrix':natrix}
labels={'natrix':['Natrix','tethal/rnatrix']}
def register(reg):
 reg('natrix',"teamrustjt",[],[('fun main(args) { var a = [6, 7]; print(a[0] * a[1]); }', '42\n'), ('fun main(args) { print("Hi"); }', 'Hi\n'), ('fun main(args) { print("a\\nb"); }', 'a\nb\n')],'github.com/tethal/rnatrix')
