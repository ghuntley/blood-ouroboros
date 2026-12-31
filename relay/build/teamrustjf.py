from json import dumps
def lumenstatic(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'let message: str = '+dumps(s,ensure_ascii=False)+'; print(message);\n'
wrap={'lumenstatic':lumenstatic}
labels={'lumenstatic':['Lumen (pandeylakshya207-max)','pandeylakshya207-max/lumen']}
def register(reg):
 reg('lumenstatic',"teamrustjf",[],[('fn twice(n:int) -> int { return 2*n; } if twice(21)==42 { print("yes"); }', 'yes\n'), ('let message: str = "Hi"; print(message);', 'Hi\n'), ('let message: str = "a\\nb"; print(message);', 'a\nb\n')],'github.com/pandeylakshya207-max/lumen')
