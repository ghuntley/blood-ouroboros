import json
def encode(s):
    assert s.endswith('\n')
    return 'ej item '+json.dumps(s[:-1],ensure_ascii=False)+'\nje item\n'
controls=[
    ('ej i 0\nbe i bbb 3\nee i 1\nje i\nbee\n','1\n2\n3\n'),
    ('eb t ["Hello", "World"]\nbeej v t 1\nje v\n','World\n'),
    ('ej i 6\nbje i eeee 3 jj 0\nej j i b 7\nje j\nbje\n','42\n'),
    ('jeb\nej n 20\nee n 5\nje n\njeeb\nje n\n','25\n')]
negative='be i'
labels={'jeb':['Jeb','Original Jeb subset / CPython WASI']}
wrap={'jeb':encode}
def register(reg):
    reg('jeb','python',['-B','/tools/spire48656c/jeb.py'],controls,'esolangs.org/w/index.php?title=Jeb&oldid=134097')
