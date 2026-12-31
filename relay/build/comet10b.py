import re
def encode(s):
    assert s.isascii()
    return ''.join(('_' if t=='\n' else str(ord(t))+'.') if t[0] in '"\r\n' else '"'+t+'"@{' for t in re.findall(r'[^"\r\n]+|["\r\n]',s))+';'
wrap={'mail':encode}
labels={'mail':['Mail','Independent two-dimensional Mail VM / CPython WASI']}
negative='{"oops"@;'
def register(reg):
    reg('mail','python',['-B','/tools/comet10b/main.py'],[
        ('"Hello World!" @ ;','Hello World!'),
        ('6}7*,_;','42\n'),
        ('2?;v\n   >65.;','A'),
        ('12}3/}1-,;','3'),
        (encode('a"b\\c\nx'),'a"b\\c\nx')
    ],'github.com/GrahamJoonsar/Mail/tree/538de7c7ed61415e315861a07f640651a2a3e4a5')
