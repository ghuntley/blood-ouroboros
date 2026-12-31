import re
def encode(s):
    assert s.isascii()
    body=''.join('psh "'+t+'"\n' if len(t)>1 or t[0] not in '"#\\\n\r\t' else 'psh '+str(ord(t))+'\n' for t in re.findall(r'[^"#\\\n\r\t]+|.',s,re.S))
    return body+'rev\nwhl len != 0:\n    pot\n'
wrap={'threechr':encode}
labels={'threechr':['3chr','3chr dual-stack control-flow interpreter / CPython WASI']}
controls=[
('psh "zyx"\nwhl len != 0:\n    pot','xyz'),
('psh 7\npop a\nlop 3:\n    psh a\n    psh 2\n    mul\n    pop a\npsh a\npit','56 '),
('def put:\n    obx\n    pot\npsh 65\npbx\ncif len == 0:\n    put\nels:\n    dis','A'),
('psh 10\npsh 3\nsub\npsh 2\ndiv\npit','3 '),
(encode('a"b#\\\nc'), 'a"b#\\\nc')]
bad='psh 2\nadd'
def register(reg):
    reg('threechr','python',['-B','/tools/comet20a.py'],controls,'esolangs.org/w/index.php?title=3chr&oldid=208565')
