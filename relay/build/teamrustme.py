from json import dumps
def abrase(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() -> Unit {\nprintln('+dumps(s,ensure_ascii=False).replace('{','\\u{7b}')+')\n}\n'
wrap={'abrase':abrase}
labels={'abrase':['Abrase','KHN190/Abrase']}
def register(reg):
 reg('abrase',"teamrustme",[],[('fn main() -> Unit {\nprintln((6 * 7).to_s())\n}', '42\n'), ('fn main() -> Unit {\nprintln("Hi")\n}', 'Hi\n'), ('fn main() -> Unit {\nprintln("a\\nb")\n}', 'a\nb\n')],'github.com/KHN190/Abrase')
