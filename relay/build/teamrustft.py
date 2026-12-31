from json import dumps
def piccolo(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'piccolo':piccolo}
labels={'piccolo':['Piccolo','zphixon/piccolo']}
def register(reg):
 reg('piccolo',"teamrustft",[],[('print(6*7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/zphixon/piccolo')
