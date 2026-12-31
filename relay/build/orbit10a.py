import re
def dbondb(s):
    assert s.isascii()
    return ''.join('pa%d;'%ord(piece) if len(piece)==1 and piece in ";'\\\r\n\t" else 'ps'+piece+';' for piece in re.findall(r"[^;'\\\r\n\t]+|[;'\\\r\n\t]",s))+'e;'
wrap={'dbondb':dbondb}
labels={'dbondb':['Dbondb','Independent Dbondb interpreter / CPython WASI']}
def register(reg):
    reg('dbondb','python',['-B','/tools/orbit10a/db.py'],[
        ('sn5;scn;-c1;l;*nc;-c1;?cl;pvn;pa10;e;','120\n'),
        ('sa6;gstimes;pva;e;ltimes;*a7;r;','42'),
        ('ra;rb;_ab;pv a;e;d;hello ;world;'.replace('pv a','pva'),'hello world'),
        ('sa3;lloop;pva;-a1;?aloop;e;','321'),
        (dbondb("a;'b\\c\nd"),"a;'b\\c\nd")],'esolangs.org/w/index.php?title=Dbondb&oldid=109121')
