def geompp(s):
    assert s.endswith('\n')
    out=''
    for line in s[:-1].split('\n'):
        assert ' '.join(line.split())==line and '"' not in line.split(),repr(line[:80])
        out+='" '+line+' "\n'
    return out
wrap={'geompp':geompp}
labels={'geompp':['Geom++','Geom++ console stack and geometric intersections / CPython WASI']}
def register(reg):
    reg('geompp','python',['-B','/tools/comet12c/main.py'],[
        ('> origin > unit origin origin @ > _ ( origin origin @ > _ ) > nil nil * ( " Hello, world! " ) > hello hello *','Hello, world!\n'),
        ('( " no " ) > n ( " yes " ) > y n y n y / > _ ? *','no\n'),
        ('( " no " ) > n ( " yes " ) > y n y n y @ > _ > _ y n @ > _ ? *','yes\n'),
        ('( " a " | " b " ) > show show * show *','a\nb\n')
    ],'esolangs.org/w/index.php?oldid=30181')
