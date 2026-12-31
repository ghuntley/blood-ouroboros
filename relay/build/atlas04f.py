def encode(s):
    assert s.isascii() and s.count('(')==s.count(')')
    return 'say ('+s+')'
wrap={'passlang':encode}
labels={'passlang':['Pass','Local expression and nested try subset / CPython WASI']}
controls=[
    ('say try(1\n2\n3)+1','4'),
    ('a:=2\nsay a+3\nsay a*4\nsay a','52020'),
    ('7:=b\nsay b\nsay 1+2*3','77'),
    ('a:=(hello)\nsay a+( world)\nsay a','hello worldhello world'),
    ('code:=(say 8*3)\nsay try code+1','25'),
    (encode('a(b(c)) d\n'),'a(b(c)) d\n')]
def register(reg):
    reg('passlang','python',['-B','/tools/atlas04f/interpreter.py'],controls,'esolangs.org/wiki/Pass')
