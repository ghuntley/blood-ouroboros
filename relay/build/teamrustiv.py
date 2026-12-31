from json import dumps
def omnilang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() { print '+dumps(s,ensure_ascii=False)+'; }\n'
wrap={'omnilang':omnilang}
labels={'omnilang':['OmniLang','avkad3/Omnilang']}
def register(reg):
 reg('omnilang',"teamrustiv",[],[('fn main() { चर कुल = 6। print कुल * 7; }', '42\n'), ('fn main() { print "Hi"; }', 'Hi\n'), ('fn main() { print "a\\nb"; }', 'a\nb\n')],'github.com/avkad3/Omnilang')
