from json import dumps
def ketchup(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'putsln('+dumps(s,ensure_ascii=False)+')\n'
wrap={'ketchup':ketchup}
labels={'ketchup':['Ketchup','nilq/ketchup']}
def register(reg):
 reg('ketchup',"teamrustei",[],[('putsln(6*7)', '42\n'), ('putsln("Hi")', 'Hi\n'), ('putsln("a\\nb")', 'a\nb\n')],'github.com/nilq/ketchup')
