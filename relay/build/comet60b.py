import re
def encode(s):
    assert s.isascii()
    # Strings are byte arrays. A singleton is sufficient for a quote or newline.
    return ''.join('['+str(ord(piece))+']O' if i%2 else '"'+piece+'"O' for i,piece in enumerate(re.split(r'(["\\\x00-\x1f])',s)) if piece)+'\n'
wrap={'unigolf':encode}
labels={'unigolf':['UniGolf','Byte arrays, stacks, boxes and functions / CPython WASI']}
controls=[
('6H*O','42'),('12C-_{1+}@O;','11'),
('3{"A"O}✇','AAA'),('4C>{"yes"O}{"no"O}?','yes'),
('4~🄱2↔7O1↔🄱O','74'),
('"abc""def"`O[33]O','abcdef!'),
(encode('a"b\\c\n'),'a"b\\c\n')]
negative='{65 66'
def register(reg):
    reg('unigolf','python',['-B','/tools/comet60b/unigolf.py'],controls,'esolangs.org/wiki/UniGolf')
