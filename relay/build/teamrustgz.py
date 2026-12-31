from json import dumps
def lingo(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '(-> '+dumps(s,ensure_ascii=False)+' println)\n'
wrap={'lingo':lingo}
labels={'lingo':['Lingo','bostonaholic/lingo']}
def register(reg):
 reg('lingo',"teamrustgz",[],[('(println (fold (list 2 3 7) 1 *))', '42\n'), ('(-> "Hi" println)', 'Hi\n'), ('(-> "a\\nb" println)', 'a\nb\n')],'github.com/bostonaholic/lingo')
