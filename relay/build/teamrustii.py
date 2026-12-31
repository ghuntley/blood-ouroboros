from json import dumps
def swan(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() { print('+dumps(s,ensure_ascii=False)+') }\n'
wrap={'swan':swan}
labels={'swan':['Swan','danielzanthosh/Swan']}
def register(reg):
 reg('swan',"teamrustii",[],[('fn main() { n := 6 * 7\n print("sum = \\(n)") }', 'sum = 42\n'), ('fn main() { print("Hi") }', 'Hi\n'), ('fn main() { print("a\\nb") }', 'a\nb\n')],'github.com/danielzanthosh/Swan')
