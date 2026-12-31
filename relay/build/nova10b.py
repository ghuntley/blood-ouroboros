import re
def encode(s):
    return ';'.join('writebyte '+str(ord(t)) if t[0] in "'\"\r\n" else "write '"+t+"'" for t in re.findall(r"[^'\"\r\n]+|['\"\r\n]",s))
wrap={'maybelater':encode}
labels={'maybelater':['Maybe Later','Independent Maybe Later event subset / CPython WASI']}
negative='when x is 1 { write "oops"'
def register(reg):
    reg('maybelater','python',['-B','/tools/nova10b/main.py'],[
        ('when x is 3{print "Hello, world!"} x=2; x=3','Hello, world!\n'),
        ('when n is * {if n<3 {write n} else {writebyte 33}} n=1;n=2;n=3','12!'),
        ('local x=10-4-1; print x;writebyte 65','7\nA'),
        (encode('one\ntwo\'"\\'),'one\ntwo\'"\\')
    ],'esolangs.org/w/index.php?title=Maybe_Later&oldid=81173')
