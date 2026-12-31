def source(s):
    # At node n the register is 2**n. 3 always passes, then multiply by 2.
    parts=s.split('\n')
    lines=[' * ']
    for i,line in enumerate(parts):
        lines.append((' R*' if i==0 else '  *')+('0.' if i==len(parts)-1 else '3²:')+line)
    return '\n'.join(lines+[' * '])
wrap={'ratr11':source}
labels={'ratr11':['Ring-around-the-Rosie','Register divisibility and prime-power ring traversal / Python WASI']}
reject=('R*', 'bad ring')
def register(reg):
    reg('ratr11','python',['-B','/tools/arc49711a/main.py'],[(' * \n R*3²:one\n  *0.two\n * ', 'one\ntwo'), (' * \n R*3⁴\n  *0.skip\n  *0.hit\n * ', 'hit'), (' * \n R*2²3²\n  *0:ok\n * ', 'ok\n')],'esolangs.org/w/index.php?title=Ring-around-the-Rosie&oldid=196556')
