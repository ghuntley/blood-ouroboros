from json import dumps
def alloyscript(s):
 assert s.endswith('\n')
 s=s[:-1]
 body=dumps(s,ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace("'",r"\'").replace('${',r'\${')
 return "print('"+body+"');\n"
wrap={'alloyscript':alloyscript}
labels={'alloyscript':['AlloyScript','oguntimehinolamide12-lgtm/photon']}
def register(reg):
 reg('alloyscript',"teamrustki",[],[('let x = 6; print("${x * 7}");', '42\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/oguntimehinolamide12-lgtm/photon')
