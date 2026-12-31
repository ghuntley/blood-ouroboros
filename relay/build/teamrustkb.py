from json import dumps
def jabr(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print '+dumps(s,ensure_ascii=False)+';\n'
wrap={'jabr':jabr}
labels={'jabr':['Jabr','qwetls/jabr']}
def register(reg):
 reg('jabr',"teamrustkb",[],[('fn seven(x) { return x * 7; } print seven(6);', '42\n'), ('print "Hi";', 'Hi\n'), ('print "a\\nb";', 'a\nb\n')],'github.com/qwetls/jabr')
