def emit(s):
    assert ';' not in s
    return 'l'+s+';'
wrap={'esochar':emit}
labels={'esochar':['EsoChar','EsoChar v1 registers and output / CPython WASI']}
negative='lunterminated'
def register(reg):
    reg('esochar','python',['-B','/tools/pulse57b.py'],[
       ('0^^^vL','2'),('1^^7^L1Ln','12\n'),('lHi ;2^^^Ln','Hi 3\n')],'esolangs.org/w/index.php?title=EsoChar&oldid=166062')
