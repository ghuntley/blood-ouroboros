def tandem(s):
    text=s.replace('\\','\\\\').replace('"','\\"').replace('\n',r'\{000a}').replace('\r',r'\{000d}')
    return '{B:I,O}%O...->"'+text+'"\n'
wrap={'tandem':tandem}
labels={'tandem':['Tandem','Tandem batch rewrite algebra / CPython WASI']}
def register(reg):
    reg('tandem','python',['-B','/tools/atlas15d/main.py'],[
        ('{B:I,O}O->000ba & O0...->...*','ab'),
        ('{B:I,O}O->x & ((Ox->b & Oy->z) | Ox->c)','c'),
        ('{B:I,O}Q->a & (Qa->b | Qb->a) & Qb->b & O->yes','sey'),
        ('{B:I,O}%O...->...a & %O...->...b','ab'),
        (tandem('"hello"\\世界\n'), '"hello"\\世界\n')
    ],'esolangs.org/w/index.php?title=Tandem&oldid=122691')
