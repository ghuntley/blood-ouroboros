def encode(s):
    assert s.endswith('\n') and '\r' not in s
    return ''.join(('def text = '+line+'\nwrite var:text\n' if line else '')+'break\n' for line in s[:-1].split('\n'))
labels={'bluefun':['BlueFun','Local BlueFun command interpreter / CPython WASI']}
wrap={'bluefun':encode}
tests=[('loop\ndefInCase x = 0\n+ x\nmul var:x 3\nwrite var:res\nif var:x = 4\nstop','36912'),('createArr a\nsetArrValue a 1 xyz\ngetArrValue a 1\ngetCharAt var:res 2\njoinStr var:res z\nwrite var:res\nbreak','yz\n'),(encode('ab  cd\n\n'),'ab  cd\n\n')]
def register(reg):
    reg('bluefun','python',['-B','/tools/comet29b/main.py'],tests,'esolangs.org/w/index.php?title=BlueFun&oldid=162485')
