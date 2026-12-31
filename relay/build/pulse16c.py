def encode(t):
    assert t.isascii() and t.endswith('\n') and '"' not in t and '\r' not in t
    return ''.join('< "'+line+'"\n' for line in t[:-1].split('\n'))
wrap={'soplan':encode}
labels={'soplan':['SOPLAN','Independent expression and block interpreter / CPython WASI']}
controls=[('x = 1\nwhile x <= 3\n    < x\n    x = x + 1','1\n2\n3\n'),('y = 8 * (3 + 2)\nif y % 2 = 0\n    < y + 2\nelse\n    < 0','42\n'),('[demo]\nif 0 > 1\n    < 5\nelse\n    < "a" + "bc"','abc\n'),(encode('x\n\n [bracket]\n'),'x\n\n [bracket]\n')]
negative='while 1 < 2\n< 4'
def register(reg):reg('soplan','python',['-B','/tools/pulse16c/soplan.py'],controls,'esolangs.org/wiki/SOPLAN')
