import json
def encode(s):
    assert s.endswith('\n')
    return 'toss '+json.dumps(s[:-1])+'\ncatch boomerang\n'
wrap={'boomerlang':encode}
labels={'boomerlang':['Boomerlang','Directional line machine subset / CPython WASI']}
controls=[
    ('if throws = 1: catch boomerang\ntoss throws\nthrow boomerang','0\n1\n'),
    ('x = 7\nx *= 6\ntoss "value", x\ncatch boomerang','value 42\n'),
    ('throw boomerang 2 feet south\ntoss 0\ntoss throws\ncatch boomerang','1\n'),
    ('b = 1\nif b = 2: catch boomerang\ntoss b\nb += 1','1\n2\n'),
    (encode('a\n"X", b\\c\n'),'a\n"X", b\\c\n')]
def register(reg):
    reg('boomerlang','python',['-B','/tools/orbit04c/interpreter.py'],controls,'esolangs.org/wiki/Boomerlang')
