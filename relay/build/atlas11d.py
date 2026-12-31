def aeolbonn(s):
    program=['1','4',':unreachable','0']
    lines=s.split('\n')
    for i,line in enumerate(lines):
        if line:program.append(':'+line)
        if i<len(lines)-1:program.append(':')
    return '\n'.join(program)+'\n'
wrap={'aeolbonn':aeolbonn}
labels={'aeolbonn':['Aeolbonn','Aeolbonn bit memory and jump interpreter / CPython WASI']}
controls=[
('0\n1\n8\n1\n:1\n:\n4\n1\n:0\n','0'),
('>\n*\n6\n:bad\n3\n:bad\n*\n10\n:ok\n:\n','ok\n'),
('1\n4\n:no\n:skip\n:yes\n','yes'),
('>\n>\n<\n*\n8\n:bad\n3\n:bad\n:ok\n','ok'),
(aeolbonn('a\n\n:b\n::\nlast'),'a\n\n:b\n::\nlast')]
def register(reg):
    reg('aeolbonn','python',['-B','/tools/atlas11d/main.py'],controls,'esolangs.org/wiki/Aeolbonn')
