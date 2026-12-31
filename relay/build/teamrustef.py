from json import dumps
def arcana(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'spell main() { cast '+dumps(s,ensure_ascii=False)+' }\n'
wrap={'arcana':arcana}
labels={'arcana':['Arcana','Nxcromxncer/arcana']}
def register(reg):
 reg('arcana',"teamrustef",[],[('spell main() { cast 6*7 }', '42\n'), ('spell main() { cast "Hi" }', 'Hi\n'), ('spell main() { cast "a\\nb" }', 'a\nb\n')],'github.com/Nxcromxncer/arcana')
