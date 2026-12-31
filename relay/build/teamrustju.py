from json import dumps
def elara(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+')\n'
wrap={'elara':elara}
labels={'elara':['Elara','elara-lang/elara']}
def register(reg):
 reg('elara',"teamrustju",[],[('let x = 6; print("{x * 7}")', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/elara-lang/elara')
