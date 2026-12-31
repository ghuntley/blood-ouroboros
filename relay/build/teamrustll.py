from json import dumps
def razlang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'razlang':razlang}
labels={'razlang':['RazLang','Razberry-Studio/RazLang']}
def register(reg):
 reg('razlang',"teamrustll",[],[('a = 6\nif a > 3\n print(a * 7)\nelse\n print(0)\nend', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/Razberry-Studio/RazLang')
