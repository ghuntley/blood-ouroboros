def shoelips(s):
    assert s.endswith('\n')
    lines=s[:-1].split('\n')
    for text in lines:
        assert text==' '.join(text.split()) and not set(text.split())&{'(',')'}
    return ''.join('( '+text+' ) print\n' for text in lines)
wrap={'shoelips':shoelips}
labels={'shoelips':['Shoelips','Original postfix block interpreter / CPython WASI']}
negative={'shoelips':('( incomplete print','unterminated block')}
def register(reg):
    reg('shoelips','python',['-B','/tools/nova08a/main.py'],[
        ('10 foo def $foo ( foo is ) concat print','foo is 10\n'),
        ('6 x def ( 7 $x multi print ) ( 6 $x == ) if','42\n'),
        ('3 i def ( $i print 1 $i sub i set ) ( 0 $i > ) while','3\n2\n1\n'),
        ('( multi ) ( 7 6 ) exec print','42\n'),
        (shoelips('Hi $x\ntwo lines\n'),'Hi $x\ntwo lines\n'),
    ],'esolangs.org/w/index.php?title=Shoelips&oldid=73692')
