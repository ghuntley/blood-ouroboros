from json import dumps
def emily(s):
 return '(def x '+dumps(s,ensure_ascii=False)+') x\n'
wrap={'emily':emily}
labels={'emily':['Emily','Julia-b-work/emily-language']}
def register(reg):
 reg('emily',"teamrustgq",[],[('(def f (fn (n) (* n 7))) (f 6)', '42'), ('(def x "Hi") x', 'Hi'), ('(def x "a\\nb") x', 'a\nb')],'github.com/Julia-b-work/emily-language')
