from json import dumps
def axiom(s):
 assert s.endswith('\n')
 return 'fn main() -> i64 { print('+dumps(s[:-1],ensure_ascii=False)+'); return 0; }\n'
wrap={'axiom':axiom}
labels={'axiom':['Axiom','exhuzaifa/axiom-lang']}
def register(reg):
 reg('axiom','python',['-B','/tools/pyad27/run.py'],[('fn main() -> i64 { let x: i64 = 6; print(x*7); return 0; }','42\n'),('fn main() -> i64 { print(3+2); return 0; }','5\n'),(axiom('a"b\nc\n'),'a"b\nc\n')],'github.com/exhuzaifa/axiom-lang')
