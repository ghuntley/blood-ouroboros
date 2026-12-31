from json import dumps
def kaju(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'escreva('+dumps(s,ensure_ascii=False)+')\n'
wrap={'kaju':kaju}
labels={'kaju':['Kaju','kaju-projects/kaju-lang']}
def register(reg):
 reg('kaju',"teamrustil",[],[('escreva($"valor {6*7}")', 'valor 42\n'), ('escreva("Hi")', 'Hi\n'), ('escreva("a\\nb")', 'a\nb\n')],'github.com/kaju-projects/kaju-lang')
