from json import dumps
def pea(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() { println!(b'+dumps(s,ensure_ascii=False)+'); }\n'
wrap={'pea':pea}
labels={'pea':['Pea','sunjay/pea']}
def register(reg):
 reg('pea',"teamrustlq",[],[('fn main() { let x=6; x=x*7; println!(x); }', '42\n'), ('fn main() { println!(b"Hi"); }', 'Hi\n'), ('fn main() { println!(b"a\\nb"); }', 'a\nb\n')],'github.com/sunjay/pea')
