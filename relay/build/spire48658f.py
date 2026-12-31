import json
def encode(s):
 return 'reduce in STRING : '+json.dumps(s)+' + "" .\n'
wrap={'maudef':encode}
labels={'maudef':['Maude system','Ground functional module terms on integer and string carriers / CPython WASI']}
controls=[('red in NAT : 2 + 3 + 5 .', '10'), ('red in STRING : "AA" + "BB" .', 'AABB'), ('fmod SUM is\nprotecting NAT .\nop count : -> Nat .\neq count = 7 .\nendfm\nred in SUM : count + count .', '14')]
negative='red in NAT : unknown .'
def register(reg):reg('maudef',"python",["-B","/tools/spire48658f/main.py"],controls,'maude.cs.illinois.edu/maude1/manual/maude-manual-html/maude-manual_9.html')
