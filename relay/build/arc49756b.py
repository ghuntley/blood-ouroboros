def encode(s):
    assert not set(';#\n\r')&set(s)
    return 'p! '+s
controls=[('l 3 p! x;p .','xxx.\n'),('p yes#p no','yes\n'),('? 2;l 2 @ 2\nsea','sea\nsea\n'),('l 2 l 3 p! -','------')]
negative='l x p ok'
labels={'gasterisk':['G*','Original G* subset / CPython WASI']}
wrap={'gasterisk':encode}
def register(reg):
    reg('gasterisk','python',['-B','/tools/arc49756b/gasterisk.py'],controls,'esolangs.org/w/index.php?title=G%2A&oldid=191831')
