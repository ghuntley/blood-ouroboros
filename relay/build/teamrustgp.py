from json import dumps
def vivid(s):
 return 'let main = '+dumps(s,ensure_ascii=False)+';\n'
wrap={'vivid':vivid}
labels={'vivid':['Vivid','software-is-art/vivid']}
def register(reg):
 reg('vivid',"teamrustgp",[],[('let main = next (1 fby 42);', '42'), ('let main = "Hi";', 'Hi'), ('let main = "a\\nb";', 'a\nb')],'github.com/software-is-art/vivid')
