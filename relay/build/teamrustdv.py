from json import dumps
def swaraj(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'bol '+dumps(s,ensure_ascii=False)+'\n'
wrap={'swaraj':swaraj}
labels={'swaraj':['Swaraj','obhor/swaraj']}
def register(reg):
 reg('swaraj',"teamrustdv",[],[('bol 6*7', '42\n'), ('bol "Hi"', 'Hi\n'), ('bol "a\\nb"', 'a\nb\n')],'github.com/obhor/swaraj')
