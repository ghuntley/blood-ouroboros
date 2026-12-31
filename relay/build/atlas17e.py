def bffuck(s):
    assert s.isascii() and '\r' not in s and '\n' not in s
    return 'print('+s+')'
labels={'bffuck':['BFFuck','None1 / CPython WASI']}
wrap={'bffuck':bffuck}
def register(reg):
    reg('bffuck','python',['-B','/tools/atlas17e/main.py'],[
        ('a=255\nadd(a,2)\nout(a)','1'),
        ('a=65\na->b\nout(a)\noutc(b)','0A'),
        ('a=3\nwhile(a)\nout(a)\nsub(a,1)\nendwhile','321'),
        ('a=42\neq(a,41)\nif(a)\nprint(no)\nelse\nprint(yes)\nendif','yes'),
        (bffuck('Hello World!'),'Hello World!')
    ],'esolangs.org/w/index.php?title=BFFuck&oldid=207928')
