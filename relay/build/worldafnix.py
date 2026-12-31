import json
def afnix(s):
    if not s.isascii() or any(ord(c)<32 and c not in '\t\n\r' for c in s):raise ValueError('expected AFNIX ASCII text')
    return 'const payload '+json.dumps(s)+'\nprint payload\n'
wrap={'afnix':afnix}
labels={'afnix':['Afnix','AFNIX 3.8.0 subset / CPython WASI']}
def register(reg):
    reg('afnix','python',['-B','/tools/worldafnix/main.py'],[
        ('println (* 123 234)\n','28782\n'),
        ('const x 6\ntrans y 4\ntrans y (+ y 3)\nprintln (* x y)\n','42\n'),
        ('println (if (< 4 3) 0 (- 50 8))\n','42\n'),
        ('const message "hello"\nprint (+ message "!")\n','hello!'),
        (afnix('a"b\nc\\d\t'),'a"b\nc\\d\t')],'deb.debian.org/debian/pool/main/a/afnix/afnix_3.8.0.orig.tar.gz')
