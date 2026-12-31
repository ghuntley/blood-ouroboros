import json
def encode(s):return 'print('+json.dumps(s,ensure_ascii=False)+',nil)\n'
wrap={'thpair':encode}
labels={'thpair':['Th','Named pairs with scoped constants / CPython WASI']}
def register(reg):
 reg('thpair','python',['-B','/tools/pulse02a/th.py'],[
 ('print("value ",+(2,*(5,8)))','value 42'),
 ('print(let(u,9),-(u,4))','5'),
 ('print("hello",print("-", "world"))','hello-world'),
 (encode('a"β\\\n'),'a"β\\\n')],'https://esolangs.org/w/index.php?title=Th&oldid=79391')
