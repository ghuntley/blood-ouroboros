from json import dumps
def laadle(s):
 assert s.endswith('\n')
 s=s[:-1]
 assert not s.endswith(chr(92))
 return 'bol '+chr(34)+s.replace(chr(34),chr(92)+chr(34))+chr(34)+'\n'
wrap={'laadle':laadle}
labels={'laadle':['LaadleLang','code-withAshish/LaadleLang']}
def register(reg):
 reg('laadle',"teamrustgu",[],[('laadle x hai 6\nbol x * 7', '42\n'), ('bol "Hi"', 'Hi\n'), ('bol "a\nb"', 'a\nb\n')],'github.com/code-withAshish/LaadleLang')
