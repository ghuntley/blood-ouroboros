from json import dumps
def satukitan(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'sipus '+dumps(s,ensure_ascii=False)+'\n'
wrap={'satukitan':satukitan}
labels={'satukitan':['Satukitan','takeshiD/satukitan-rs']}
def register(reg):
 reg('satukitan',"teamrustfn",[],[('sipus (ritas ra ru)', 'ro\n'), ('sipus "Hi"', 'Hi\n'), ('sipus "a\\nb"', 'a\nb\n')],'github.com/takeshiD/satukitan-rs')
