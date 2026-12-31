from json import dumps
def boyia(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'BY_Log('+dumps(s,ensure_ascii=False)+');\n'
wrap={'boyia':boyia}
labels={'boyia':['Boyia','damonyan1985/boyia']}
def register(reg):
 reg('boyia',"teamrustjg",[],[('fun twice(n) { return n * 2; } BY_Log(twice(21));', '42\n'), ('BY_Log("Hi");', 'Hi\n'), ('BY_Log("a\\nb");', 'a\nb\n')],'github.com/damonyan1985/boyia')
