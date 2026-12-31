def encode(s):
    assert '\r' not in s and '\n' not in s and s==s.rstrip()
    return 'write the string:'+s
wrap={'cbiasipos':encode}
labels={'cbiasipos':['CBIASIPOSLESWRAOTTHNRTBTSS.SATLCD','Integer variables and jumps / CPython WASI']}
controls=[
('set the variable called x to:60\npreform operation + on x by:5\nset the value of y to the value of:x\nwrite the ascii character for the variable:y','A'),
('set the variable called n to:3\nif variable is not 0:n\nwrite the string:hi\npreform operation - on n by:1\ngoto line of the number:2\ncomment\ncomment\nwrite the string:!','hihihi!'),
('set the variable called x to:139\npreform operation / on x by:2\nwrite the ascii character for the variable:x','E'),
(encode('Hi: _##'), 'Hi: _##')]
negative='set the variable called x to:abc'
def register(reg):
    reg('cbiasipos','python',['-B','/tools/comet60a/english.py'],controls,'github.com/bytespacegames/CBIASIPOSLESWRAOTTHNRTBTSS.SATLCD/tree/ebcd8a64b99668a8aa749ab72ae50cef16331b3f')
