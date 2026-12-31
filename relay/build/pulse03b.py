def fist(s):
    assert s.endswith('\n') and '\r' not in s
    lines=s[:-1].split('\n')
    assert all(line.rstrip()==line for line in lines)
    return ''.join('.'+line+'\n' for line in lines)
wrap={'fist':fist}
labels={'fist':['Fist','Independent Fist finite-state interpreter / CPython WASI']}
def register(reg):
    reg('fist','python',['-B','/tools/pulse03b/fist.py'],[
       ('>ok\n.no\n:ok\n.yes','yes\n'),
       ('>start\n:later\n.B\n>end\n:start\n.A\n>later\n:end','A\nB\n'),
       ('. a>b\n.\n.end',' a>b\n\nend\n'),
       ('missing>fail\n.OK','OK\n'),
       (fist('.\n>label\n'),'.\n>label\n')],'esolangs.org/w/index.php?title=Fist&oldid=98505')
