from json import dumps
def teenager(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'say '+dumps(s,ensure_ascii=False)+'\n'
wrap={'teenager':teenager}
labels={'teenager':['Teenager','oddurs/teenager']}
def register(reg):
 reg('teenager',"teamrustfi",[],[('say 6*7', '42\n'), ('say "Hi"', 'Hi\n'), ('say "a\\nb"', 'a\nb\n')],'github.com/oddurs/teenager')
