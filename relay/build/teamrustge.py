from json import dumps
def hebi(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print '+dumps(s,ensure_ascii=False).replace('→',r'\u{2192}')+'\n'
wrap={'hebi':hebi}
labels={'hebi':['Hebi','jprochazk/hebi']}
def register(reg):
 reg('hebi',"teamrustge",[],[('x := 6\nprint x*7', '42\n'), ('print [3,5,7][1]', '5\n'), ('print "a\\nb"', 'a\nb\n')],'github.com/jprochazk/hebi')
