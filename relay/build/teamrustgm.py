from json import dumps
def cussy(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'int whitecap() { jole('+dumps(s,ensure_ascii=False)+'); verify 0; }\n'
wrap={'cussy':cussy}
labels={'cussy':['Cussy','cussylang/cussylang']}
def register(reg):
 reg('cussy',"teamrustgm",[],[('int whitecap() { int a = 6; jole(a*7); verify 0; }', '42\n'), ('int whitecap() { jole("Hi"); verify 0; }', 'Hi\n'), ('int whitecap() { jole("a\\nb"); verify 0; }', 'a\nb\n')],'github.com/cussylang/cussylang')
