from json import dumps
def rambo(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+');\n'
wrap={'rambo':rambo}
labels={'rambo':['Rambo','CodingWithTaj/rambo']}
def register(reg):
 reg('rambo',"teamrustkd",[],[('let d = {n:6}; print("{d.n * 7}");', '42\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/CodingWithTaj/rambo')
