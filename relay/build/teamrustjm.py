from json import dumps
def zxui(s):
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'zxui':zxui}
labels={'zxui':['Zxui','zxuii/zxui-lang']}
def register(reg):
 reg('zxui',"teamrustjm",[],[('let m = { answer = 42 }; print(m.answer);', '42'), ('print("Hi")', 'Hi'), ('print("a\\nb")', 'a\nb')],'github.com/zxuii/zxui-lang')
