def stars15(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and not s.startswith(('☆','*'))
    assert not any(a in s for a in ('++','+*','+☆'))
    return '*+☆*☆+☆'+s[:-1]+'+**☆+☆☆☆\n'
wrap={'stars15':stars15}
labels={'stars15':['S T ☆ R S .','Counter and jump subset / CPython WASI']}
def register(reg):
    reg('stars15','python',['-B','/tools/atlas15f/main.py'],[
        ('*+*+*+*+*☆','4\n'),
        ('*+*+*+☆*☆+*☆+**☆+☆☆☆','3\n2\n1\n'),
        ('*+*+☆**+*☆+☆abc+***','0abc\n'),
        ('☆x+y+☆z','x+y\nz\n'),
        (stars15('hello\n'),'hello\n')
    ],'esolangs.org/w/index.php?title=S_T_%E2%98%86_R_S_.&oldid=208475')
def amethyst_ascii(s):
    import json
    import re
    args=','.join('chr('+str(ord(p))+')' if p in ('☆','{','}') else json.dumps(p) for p in re.split(r'([☆{}])',s))
    return 'print('+args+',sep="",end="")\n'
wrap['amethyst']=amethyst_ascii
