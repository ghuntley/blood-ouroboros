def pysembly(s):
    assert s.endswith('\n') and '\r' not in s
    lines=s[:-1].split('\n')
    assert all(x and x!='inp' and not x.startswith('inp ') and not (x.startswith('v') and x[1:].isdigit()) for x in lines)
    return ''.join('store '+line+'\nrecall '+str(i)+'\n' for i,line in enumerate(lines,1))
wrap={'pysembly':pysembly}
labels={'pysembly':['Pysembly','Pysembly 4.1 .psmb memory and control subset / CPython WASI']}
controls=[
    ('store 3\nrecall 1\ndecrement 1\nif v1\n>\n0\n1\njump 2\nquit\n','3\n2\n1\n'),
    ('store 7\nstore v1\nmultiply 2\n6\ndelete 1\nrecall 1\n','42\n'),
    (pysembly('Hello, world!\na"b\\c\n'),'Hello, world!\na"b\\c\n')]
def register(reg):
    reg('pysembly','python',['-B','/tools/atlas02e/pysembly.py'],controls,'esolangs.org/w/index.php?title=Pysembly&oldid=156312')
