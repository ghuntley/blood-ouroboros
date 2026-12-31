from json import dumps
def melilang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'show '+dumps(s,ensure_ascii=False)+'\n'
wrap={'melilang':melilang}
labels={'melilang':['MeliLang','ahmadwafii11/meli']}
def register(reg):
 reg('melilang',"teamrustih",[],[('let factor be 6\nshow factor * 7', '42\n'), ('show "Hi"', 'Hi\n'), ('show "a\\nb"', 'a\nb\n')],'github.com/ahmadwafii11/meli')
