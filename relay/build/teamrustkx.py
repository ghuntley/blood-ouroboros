from json import dumps
def zeroscript(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'zeroscript':zeroscript}
labels={'zeroscript':['ZeroScript','ZeroScripts-lang/Zeroscripts']}
def register(reg):
 reg('zeroscript',"teamrustkx",[],[('print(6*7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/ZeroScripts-lang/Zeroscripts')
