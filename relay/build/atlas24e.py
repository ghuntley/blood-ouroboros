import re
def encode(s):
    assert s.endswith('\n') and s.isascii()
    args=[f'string({ord(x)})' if i%2 else '"'+x+'"' for i,x in enumerate(re.split(r'([\x00-\x1f"\\\x7f])',s[:-1])) if x]
    return 'print strcat('+', '.join(args or ['""'])+')\n'
wrap={'nyquist':encode}
labels={'nyquist':['Nyquist','Nyquist SAL scalar and loop subset / CPython WASI']}
controls=[
 ('define variable acc = 0\nloop\n for i from 1 to 6\n set acc += i\nend\nprint 2 * acc\n','42\n'),
 ('variable n = 1\nloop\n repeat 3\n print n\n set n *= 2\nend\n','1\n2\n4\n'),
 ('print strcat(string(65), string(66)), #?(2 < 3, 42, 0)\n','AB 42\n'),
 ('loop\n for i from 2 below 8 by 2\n print i\nend\n','2\n4\n6\n'),
 (encode('hello "world"\n\\\n'),'hello "world"\n\\\n')]
def register(reg):
    reg('nyquist','python',['-B','/tools/atlas24e/sal.py'],controls,'www.cs.cmu.edu/~rbd/doc/nyquist/part8.html')
