def aeav(s):
    assert '"' not in s and '\n' not in s
    return 'text = "'+s+'"\nout text\n'
wrap={'aeav':aeav}
labels={'aeav':['AEAV','Infinitehexagon / CPython WASI']}
def register(reg):
    reg('aeav','python',['-B','/tools/orbit16e/aeav.py'],[
        ('x = "Hello, "\nx = $$ "World!"\nout x','Hello, World!'),
        ('x = "ab"\nx = [x]\nrev x\nout x','baba'),
        ('n = 6\nx = [n] mul 7\nif x > 10\nout x','42'),
        ('a = 1\nloop 3\nout a\na = 1 + [a]\n;loop','123'),
        (aeav('sample'),'sample')
    ],'esolangs.org/w/index.php?title=AEAV&oldid=132134')
