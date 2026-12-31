from json import dumps
def skyhetu(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'skyhetu':skyhetu}
labels={'skyhetu':['SkyHetu','Kargatharaakash/skyhetu']}
def register(reg):
 reg('skyhetu',"teamrustla",[],[('state balance = 40\nbalance -> balance + 2\nprint(balance)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/Kargatharaakash/skyhetu')
