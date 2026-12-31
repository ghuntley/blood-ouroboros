def tfmg(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '>' not in s
    return 'belt data 1\nString<'+s[:-1]+'>#1 > data\ndata > print<str>\n'
wrap={'tfmg':tfmg}
labels={'tfmg':['TFMG','The Factory Must Grow bounded belt interpreter / CPython WASI']}
negative=('belt a 0\nString<bad>#1 > a','invalid belt')
def register(reg):
 reg('tfmg','python',['-B','/tools/nova13a/tfmg.py'],[
 ('belt a 2\nbelt b 1\nInt<7>#2 > a\n(a,a) > arithmetic<multiply> > b\nb > print<str>','49\n'),
 ('belt a 2\nbelt b 2\nbelt c 2\nInt<9>#2 > a\nInt<5>#1 > b\n(a,b) > greater-than > c\nc > print<bool>','true\n'),
 ('belt a 1\nbelt b 1\nbelt c 1\nString<A>#2 > a\nString<B>#2 > b\n(a,b) > id<all> > c\nc > print<str>','A\nB\nA\nB\n'),
 (tfmg('hi "x"\n'),'hi "x"\n')
 ],'esolangs.org/w/index.php?title=TFMG&oldid=136238')
