def fourme(s):
    assert s.endswith('\n') and '}' not in s and '{' not in s
    return 'P;\n'+''.join('out{'+x+'}\n' for x in s[:-1].split('\n'))+'E;\n'
wrap={'fourme':fourme}
labels={'fourme':['4ME','Normal 4ME FIFO interpreter / CPython WASI']}
tests=[
 ('P;\nadd{7}\nadd{6}\n*\nget\nE;\n','42\n'),
 ('P;\nadd{a}\nadd{b}\nstore\nget\nunstore\nget\nE;\n','b\na\n'),
 ('P;\nadd{7}\nduplicate\nadd{2}\nremove\n-\nget\nE;\n','5\n'),
 ('P;\nout{Hello, world!}\nE;\n','Hello, world!\n')]
def register(reg):
    reg('fourme','python',['-B','/tools/nova09b/fourme.py'],tests,'esolangs.org/w/index.php?title=4ME&oldid=191264')
