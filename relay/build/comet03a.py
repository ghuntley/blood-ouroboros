def phaseo(s):
    e={ord(c):'\\'+c for c in '"\'\\'}
    e.update({10:'\\n',9:'\\t'})
    assert '\r' not in s and '\0' not in s
    return '"'+(s[:-1] if s.endswith('\n') else s).translate(e)+('"p\n' if s.endswith('\n') else '"o\n')
labels={'phaseo':['O','Phase O C interpreter / WASI']}
wrap={'phaseo':phaseo}
def register(reg):
    reg('phaseo','comet03a',[],[
        ('67*o','42'),
        ('23+4*p','20\n'),
        ('"ha"3*o','hahaha'),
        ('[123]o','[1,2,3]'),
        (phaseo("a'\n\t\"X\\z"),"a'\n\t\"X\\z")],'github.com/phase/o/tree/b413309b3385a5ebb53e8a5e8fed856e062dc522')
