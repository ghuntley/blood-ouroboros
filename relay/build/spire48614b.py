import json
def emit(s):
 assert s.endswith('\n') and s.isascii()
 return 'dasso '+json.dumps(s[:-1])+'\n'
labels={'punlang':['PUN','Independent PUN scalar function and branch interpreter / CPython WASI']}
wrap={'punlang':emit}
controls=[('kam greet(naam) { dasso "Hello " + naam } greet("Lee")','Hello Lee\n'),
('i = 1 jad_tak i <= 3 { dasso i i = i + 1 }','1\n2\n3\n'),
('umar = 17 je umar >= 18 { dasso "Adult" } nahi { dasso "Minor" }','Minor\n'),(emit('two\nlines\n'),'two\nlines\n')]
def register(reg):reg('punlang','python',['-B','/tools/spire48614b/pun.py'],controls,'rosettacode.org/wiki/Category:PUN')
