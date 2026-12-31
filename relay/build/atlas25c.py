def emit(s):
    assert s.endswith('\n') and all(c=='\n' or ord(c)>=32 for c in s)
    return 'trace "'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"\n'
wrap={'matrixlang':emit}
labels={'matrixlang':['Matrixlang','renilsonjr/matrixlang']}
def register(reg):
    reg('matrixlang','python',['-B','/tools/atlas25c/run.py'],[
        ('trace 7 * 6\n','42\n'),
        ('construct n = 0\ndejavu n < 3\n trace n\n n = n + 1\nflatline\n','0\n1\n2\n'),
        ('redpill 2 < 1\n trace 2\nbluepill\n trace "right"\nflatline\n','right\n'),
        (emit('Hi "X"\\\nabc\n'),'Hi "X"\\\nabc\n')],'github.com/renilsonjr/matrixlang/tree/f6868994533a1cf5a0c34d8c0bcd03c4ec9fce23')
