def encode(s):
    assert all(c == '\n' or ' ' <= c <= '~' for c in s)
    return ' cr '.join(' 124 emit '.join('$ |'+x+'| echo$' for x in line.split('|')) for line in s.split('\n'))+'\n'

wrap={'quackery':encode}
labels={'quackery':['Quackery','Gordon Charlton Quackery / CPython WASI']}
controls=[('[ dup * ] is sq 6 sq echo','36'),('3 times [ i 65 + emit ]','CBA'),(encode('a|b\n\n$!'),'a|b\n\n$!')]
def register(reg):
    reg('quackery','python',['-B','/tools/atlas46b/run.py'],controls,'github.com/GordonCharlton/Quackery/tree/607c0f7795ef0cf95495d2f74ae2d560376fc2e9')
