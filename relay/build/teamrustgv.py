from json import dumps
def foxash(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'write('+dumps(s,ensure_ascii=False)+')\n'
wrap={'foxash':foxash}
labels={'foxash':['Foxash','FlameFirelife/foxash']}
def register(reg):
 reg('foxash',"teamrustgv",[],[('define health = 100\nhealth = health - 58\nwrite(health)', '42\n'), ('write("Hi")', 'Hi\n'), ('write("a\\nb")', 'a\nb\n')],'github.com/FlameFirelife/foxash')
