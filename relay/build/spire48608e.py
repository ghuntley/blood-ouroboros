def zyx08(s):
    assert '\n' not in s and '\r' not in s
    return 'prt'+s+'\n'
wrap={'zyx08':zyx08}
labels={'zyx08':['ZYXBasic','Numeric-slot interpreter with streamed display text / CPython WASI']}
negative={'zyx08':('str00hello','invalid slot')}
def register(reg):
    reg('zyx08','python',['-B','/tools/spire48608e/main.py'],[
       ('str0122\nstr0220\ncgv0102\nprv01','42'),
       ('str013\nprv01\ncng01-1\nifm010\ngto2','321'),
       ('str01foo\nife01bar\nprtfail\nifn01bar\nprtok','ok'),
       (zyx08('! ABC'),'! ABC')
    ],'esolangs.org/w/index.php?title=ZYXBasic&oldid=165253')
