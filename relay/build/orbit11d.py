import re
def parscript(s):
    level=0
    for m in re.finditer('[()]',s):
        level+=1 if m[0]=='(' else -1
        assert level>=0
    assert not level
    return '('+s+')p\n'
wrap={'parscript':parscript}
labels={'parscript':['ParScript','Independent ParScript list and block evaluator / CPython WASI']}
controls=[
('(hello) (world) ~ & p','worldhello'),
('6 7 * 42 - [(bad)p] [(ok)p] ?','ok'),
('{2 3 4} {4 5 6} * l 3 - [(bad)p] [(zip)p] ?','zip'),
('{1 2 3} [2 *] m 0 [+] f 12 - [(bad)p] [(sum)p] ?','sum'),
(parscript('a(b(c))\nd'),'a(b(c))\nd')]
def register(reg):
    reg('parscript','python',['-B','/tools/orbit11d/main.py'],controls,'esolangs.org/w/index.php?title=ParScript&oldid=153701')
