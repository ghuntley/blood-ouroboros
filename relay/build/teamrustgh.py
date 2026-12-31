from json import dumps
def ether(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'ether':ether}
labels={'ether':['Ether','ether-lang/ether']}
def register(reg):
 reg('ether',"teamrustgh",[],[('print([3,4,7][2] * 6)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/ether-lang/ether')
