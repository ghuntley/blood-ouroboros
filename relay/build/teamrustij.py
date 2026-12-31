from json import dumps
def astron(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'launch main { fire log('+dumps(s,ensure_ascii=False)+') land 0 }\n'
wrap={'astron':astron}
labels={'astron':['Astron','N0067H/astron']}
def register(reg):
 reg('astron',"teamrustij",[],[('launch main { payload a: int = 6 fire log(a * 7) land 0 }', '42\n'), ('launch main { fire log("Hi") land 0 }', 'Hi\n'), ('launch main { fire log("a\\nb") land 0 }', 'a\nb\n')],'github.com/N0067H/astron')
