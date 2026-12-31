from json import dumps
def han_fl(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '출력('+dumps(s,ensure_ascii=False)+')\n'
wrap={'han_fl':han_fl}
labels={'han_fl':['Han','xodn348/han']}
def register(reg):
 reg('han_fl',"teamrustmo",[],[('출력(6*7)', '42\n'), ('출력("Hi")', 'Hi\n'), ('출력("a\\nb")', 'a\nb\n')],'github.com/xodn348/han')
