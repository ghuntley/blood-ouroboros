from json import dumps
def runa(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'runa':runa}
labels={'runa':['Runa','runawrs/runa']}
def register(reg):
 reg('runa',"teamrustgf",[],[('let p = [6,7]\nprint(p[0] * p[1])', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/runawrs/runa')
