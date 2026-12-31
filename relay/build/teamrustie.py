from json import dumps
def gaul(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'println('+dumps(s,ensure_ascii=False)+')\n'
wrap={'gaul':gaul}
labels={'gaul':['Gaul','rayfdj/gaul-lang']}
def register(reg):
 reg('gaul',"teamrustie",[],[('let My Answer = 6 * 7\nprintln(My Answer)', '42\n'), ('println("Hi")', 'Hi\n'), ('println("a\\nb")', 'a\nb\n')],'github.com/rayfdj/gaul-lang')
