from json import dumps
def writ(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() { print('+dumps(s,ensure_ascii=False)+'); }\n'
wrap={'writ':writ}
labels={'writ':['Writ','PaoloBozzini/writ']}
def register(reg):
 reg('writ',"teamrustje",[],[('fn twice(n: Int) -> Int requires n >= 0 ensures result == 2 * n { return n + n; } fn main() { print(twice(21)); }', '42\n'), ('fn main() { print("Hi"); }', 'Hi\n'), ('fn main() { print("a\\nb"); }', 'a\nb\n')],'github.com/PaoloBozzini/writ')
