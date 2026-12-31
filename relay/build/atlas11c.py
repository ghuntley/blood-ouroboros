import re
def backtick(s):
    assert s.endswith('\n')
    esc=str.maketrans({c:'|'+c for c in '\\<>;|'})
    prog=[]
    for line in s[:-1].split('\n'):
        parts=line.split('#')
        if len(parts)==1:
            prog.append('!>'+line.translate(esc))
        else:
            prog.append('¡\\h<35')
            prog.append('=\\s>'+parts[0].translate(esc))
            for t in parts[1:]:
                prog.extend(('+\\s\\s\\h','+\\s\\s>'+t.translate(esc)))
            prog.append('!\\s')
    return '\n'.join(prog)+'\n'
wrap={'backtick':backtick}
labels={'backtick':['Backtick','splot.dev Backtick 1.2.0 / CPython WASI']}
controls=[
('*\\n<6<7;;!\\n\n','42.0\n'),
('=\\x>Hello;;+\\s\\x> world;;!\\s\n','Hello world\n'),
('¡\\s<65;;!\\s\n','A\n'),
(backtick('ab##XYZ|;;<v>\\n!\nsecond\n'),'ab##XYZ|;;<v>\\n!\nsecond\n')]
def register(reg):
    reg('backtick','python',['-B','/tools/atlas11c/main.py'],controls,'pypi.org/project/backtick/1.2.0/')
