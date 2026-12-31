from json import dumps
def zuno(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'zuno':zuno}
labels={'zuno':['Zuno','webdomain0126/zuno-lang']}
def register(reg):
 reg('zuno',"teamrustfq",[],[('print(6*7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/webdomain0126/zuno-lang')
