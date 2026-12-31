from json import dumps
def smew(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'smew':smew}
labels={'smew':['Smew','nilq/smew']}
def register(reg):
 reg('smew',"teamrustkg",[],[('rectangle:\n  width: 6\n  height: 7\nprint(rectangle.width * rectangle.height)\n', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/nilq/smew')
