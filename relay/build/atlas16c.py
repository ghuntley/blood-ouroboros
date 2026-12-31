import lane63h
def hollow_no_lf(s):
    return lane63h.hollow(s).removesuffix('\n')
def varstack(s):
    assert '\n' not in s
    return 'start;"'+s+';halt\n'
wrap={'varstack':varstack,'hollow':hollow_no_lf}
labels={'varstack':['VarStack','VarStack label machine / CPython WASI']}
def register(reg):
    reg('varstack','python',['-B','/tools/atlas16c/varstack.py'],[
        ("1;@A:abc;2\n2;^A;3\n3;~A;4\n4;&A;5\n5;'A;halt","abc"),
        ("a;@X:0;b\nb;$1:X;c\nc;#X=1:pass;fail\npass;'X;halt\nfail;\"bad;halt",'01'),
        ("x;@X:a;y\ny;@Y:a;z\nz;%X=Y:w;halt\nw;!X;k\nk;!X;fail\nfail;\"bad;halt",''),
        ('hello;"Hello, World!;halt','Hello, World!'),
        (varstack('a;b;c'),'a;b;c')], 'esolangs.org/w/index.php?title=VarStack&oldid=166024')
