from json import dumps
def lig(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'lig':lig}
labels={'lig':['LIG','lig-lang/lig']}
def register(reg):
 reg('lig',"teamrustjn",[],[('function times(num) as (x)\n    print(x * 7)\ntimes(6)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/lig-lang/lig')
