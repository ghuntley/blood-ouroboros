from json import dumps
def veldt(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False).replace('{','\\{').replace('}','\\}')+')\n'
wrap={'veldt':veldt}
labels={'veldt':['Veldt','pt0407/veldt']}
def register(reg):
 reg('veldt',"teamrustmi",[],[('let n = 6\nprint(n * 7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/pt0407/veldt')
