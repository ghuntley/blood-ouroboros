from json import dumps
def somni(s):
 return 'fn main() -> string { return '+dumps(s,ensure_ascii=False)+'; }\n'
wrap={'somni':somni}
labels={'somni':['Somni','somni-expr']}
def register(reg):
 reg('somni','teamrustcp',[],[('fn main() -> int { return 6 * 7; }','42'),('fn main() -> string { return "Hi"; }','Hi')],'github.com/bugadani/somni')
