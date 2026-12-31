from json import dumps
def clixs(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'clixs':clixs}
labels={'clixs':['Clixs','introlic/clixs']}
def register(reg):
 reg('clixs',"teamrusthu",[],[('let numbers = [10,20,42]\nprint(numbers[2])', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/introlic/clixs')
