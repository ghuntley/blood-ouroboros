from json import dumps
def flowdev(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'Say '+dumps(s,ensure_ascii=False)+'\n'
wrap={'flowdev':flowdev}
labels={'flowdev':['Flow (FlowDev)','zoeschlucas-design/FlowDev']}
def register(reg):
 reg('flowdev',"teamrustlx",[],[('Set x to 6\nSay x multiplied by 7', '42\n'), ('Say "Hi"', 'Hi\n'), ('Say "a\\nb"', 'a\nb\n')],'github.com/zoeschlucas-design/FlowDev')
