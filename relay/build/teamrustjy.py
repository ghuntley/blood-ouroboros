from json import dumps
def azravibe(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'say '+dumps(s,ensure_ascii=False)+'\n'
wrap={'azravibe':azravibe}
labels={'azravibe':['Azravibe','11nawid/azravibe.vibe']}
def register(reg):
 reg('azravibe',"teamrustjy",[],[('set n to 6\nsay n * 7', '42\n'), ('say "Hi"', 'Hi\n'), ('say "a\\nb"', 'a\nb\n')],'github.com/11nawid/azravibe.vibe')
