import re
def encode(s):
    assert s.isascii() and '\x00' not in s
    parts=re.split(r'([\x00-\x1f"\\#\x7f])',s)
    return '0 '+' '.join(str(ord(x)) if i%2 else '"'+x+'"' for i,x in reversed(list(enumerate(parts))) if x)+' -->\n'
wrap={'comun':encode}
labels={'comun':['Comun','unsigned stack and function interpreter subset / CPython WASI']}
controls=[('0 10 "Hello, World!" -->','Hello, World!\n'),
          ("6 @' $0 48 + -> -- . ^",'654321'),
          ("factorial: ?' $0 -- factorial * ; ^ 1 . . 4 factorial 41 + ->",'A'),
          ('0 66 65 >< -->','BA')]
def register(reg):
    reg('comun','python',['-B','/tools/orbit00e/comun.py'],controls,'esolangs.org/w/index.php?title=Comun&oldid=193278')
