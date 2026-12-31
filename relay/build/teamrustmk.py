from json import dumps
def backlang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'backlang':backlang}
labels={'backlang':['BackLang','surgeodev/BackLang']}
def register(reg):
 reg('backlang',"teamrustmk",[],[('function mul(x,y){return x*y} print(mul(6,7))', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/surgeodev/BackLang')
