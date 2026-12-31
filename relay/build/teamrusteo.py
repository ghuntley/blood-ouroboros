from json import dumps
def rach(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'rach':rach}
labels={'rach':['Rach','sirmir25/Rach']}
def register(reg):
 reg('rach',"teamrusteo",[],[('print(6*7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/sirmir25/Rach')
