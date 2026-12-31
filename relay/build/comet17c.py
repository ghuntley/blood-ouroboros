import json
def encode(s):
    assert s.endswith('\n') and s.isascii()
    return ''.join(json.dumps(line)+' println()\n' for line in s[:-1].split('\n'))
wrap={'crowbar':encode}
labels={'crowbar':['Crowbar','Crowbar recursive function and rule subset / CPython WASI']}
factorial='fac: func (i: Number) -> Number {\n rule i > 0\n if(i > 1) i * fac(i - 1) else 1\n}\n'
controls=[
(factorial+'fac(6) toString() println()','720\n'),
('add := func (a, b) { a + b }\nadd(20,22) toString() println()','42\n'),
('callTwice: func (f: Func(Int)) {\nf(1)\nf(2)\n}\ncallTwice(|x| x toString() println())','1\n2\n'),
(encode('Hello, "there"!\nNext line\n'),'Hello, "there"!\nNext line\n')]
bad=[factorial+'fac(0) toString() println()','missing(4)','"open']
def register(reg):
    reg('crowbar','python',['-B','/tools/comet17c/crow.py'],controls,'esolangs.org/w/index.php?title=Crowbar&oldid=20959')
