import json
def encode(s):
 if not s.endswith('\n'):raise ValueError('needs newline')
 return 'print:Console/WriteLine\nmsg: { ^():print('+json.dumps(s[:-1],ensure_ascii=False)+') }\nmsg()\n'
wrap={'oblivia':encode}
labels={'oblivia':['OBLIVIA','OBLIVIA closures, expressions and console aliases / CPython WASI']}
controls=[('foo: { ^():print("Hello World") }\nfoo()','Hello World'),('x:4\nf: { ^():print(x + 5) }\nf() f()','99'),('print:Console/WriteLine\na:2\nf: { ^():print(a < 3 ?+ "ok" ?- "bad") }\nf()','ok\n'),(encode('a"b\\d\n'),'a"b\\d\n')]
def register(reg):reg('oblivia','python',['-B','/tools/spire48623a.py'],controls,'esolangs.org/w/index.php?title=OBLIVIA&oldid=170647')
