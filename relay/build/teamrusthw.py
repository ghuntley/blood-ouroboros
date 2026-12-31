from json import dumps
def nody(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '(print '+dumps(s,ensure_ascii=False)+')\n'
wrap={'nody':nody}
labels={'nody':['Nody','sty00A4/nody']}
def register(reg):
 reg('nody',"teamrusthw",[],[('(print (* 6 7))', '42\n'), ('(print "Hi")', 'Hi\n'), ('(print "a\\nb")', 'a\nb\n')],'github.com/sty00A4/nody')
