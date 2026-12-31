def stupidbasic(s):
    assert '\r' not in s
    code=['program']
    for i,text in enumerate(s.split('\n')):
        if i:code.append('print newline')
        if text:code.extend(['set '+text,'store current line','load current line','print'])
    return '\n'.join(code)+'\nend program\n'
wrap={'stupidbasic':stupidbasic}
labels={'stupidbasic':['StupidBASIC','Original accumulator and block interpreter / CPython WASI']}
negative={'stupidbasic':('program\nset 7\nend loop','block mismatch')}
def register(reg):
    reg('stupidbasic','python',['-B','/tools/nova08b/main.py'],[
       ('program\n set 6\n store initial value\n set 7\n multiply initial value\n print\nend program','42'),
       ('program\nset 3\nloop\nprint\nsubtract 1\nif 0\nexit loop\nend if\nend loop\nend program','321'),
       ('program twice\nadd 21\nend program\nprogram\nset 21\ndo twice\nprint\nend program','42'),
       ('program\nsay hi\nprint newline\nset  there\nprint\nend program','hi\n there'),
       (stupidbasic('x\n\ny\n'),'x\n\ny\n'),
    ],'esolangs.org/w/index.php?title=StupidBASIC&oldid=164024')
