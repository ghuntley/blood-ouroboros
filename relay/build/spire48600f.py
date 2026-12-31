import json
def emit(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1])+')\n'
wrap={'secondcoming':emit}
labels={'secondcoming':['The Second Coming','T2C variables, integer expressions, while and if subset / CPython WASI']}
bad=[b'x = 4',b'open x\nclose x\nprint(x)']
def register(reg):
 reg('secondcoming','python',['-B','/tools/spire48600f/main.py'],[
 ('open x\nx = 4\nwhile x > 1:\n print(x, termin="")\n x = x - 1\nendwhile','432'),
 ('open x\nx = 7\nif x == 7:\n print(x*6)\nendif','42\n'),
 ('open x\nx = 2\nx = "foo"\nprint(x+x)','foofoo\n')],'esolangs.org/wiki/The_Second_Coming')
