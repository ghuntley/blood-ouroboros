def program(*lines):
    return '\n'.join(('BFDI 1a: Take the Plunge','CMD 1: Declare','TEXT 1: Variable',*lines,
                      'CMD 6: Print','TEXT 1: Variable','BFB 30: Chapter Complete'))
def emit(s):
    assert s.endswith('\n')
    lines=[]
    for i,line in enumerate(s[:-1].split('\n')):
        assert line.rstrip()==line
        if i:
            lines.extend(('CMD 6: Print','TEXT 1: Variable','CMD 11: Clear','TEXT 1: Variable'))
        if line:
            lines.extend(('CMD 2: Append','TEXT 1: Variable','MSG 1: '+line))
    return program(*lines)
wrap={'oscolang':emit}
labels={'oscolang':['OSColang','dundunlikescoding/oscolang-interpreter-js / QuickJS']}
def register(reg):
    v='TEXT 1: Variable'
    reg('oscolang','qjs',['--std','--script','/tools/orbit25a.js'],[
        (program('CMD 9: Add',v,'N 42: Delta','CMD 10: Subtract',v,'N 7: Delta'),'35\n'),
        (program('CMD 4: Word','N 2: Index','MSG 1: The Answer','CMD 2: Append',v,'MSG 0: Prior'),'Answer\n'),
        (program('CMD 2: Append',v,'MSG 1: Z','CMD 13: Code',v,'CMD 11: Clear',v,'CMD 2: Append',v,'MSG 0: Prior'),'90\n'),
        (emit('x\n\n  3 < 4\n'),'x\n\n  3 < 4\n')],'github.com/dundunlikescoding/oscolang-interpreter-js/tree/817c2897798f7d2e936ff0aac4bea659a4fb3cf9')
