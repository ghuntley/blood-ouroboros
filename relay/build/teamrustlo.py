from json import dumps
def nexa(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'module main;\nfn main() -> i32 { print('+dumps(s,ensure_ascii=False)+'); return 0; }\n'
wrap={'nexa':nexa}
labels={'nexa':['NEXA','alexiq01/NEXA']}
def register(reg):
 reg('nexa',"teamrustlo",[],[('module main;\nfn main() -> i32 { let x: i64 = 6; print(x * 7); return 0; }', '42\n'), ('module main;\nfn main() -> i32 { print("Hi"); return 0; }', 'Hi\n'), ('module main;\nfn main() -> i32 { print("a\\nb"); return 0; }', 'a\nb\n')],'github.com/alexiq01/NEXA')
