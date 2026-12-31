import re
def emit(s):
    assert s.isascii()
    out=['VAR X']
    for bit in re.findall(r'[^";\r\n]+|[";\r\n]',s):
        out.append('S X %d\nOC X'%ord(bit) if bit in ('"',';','\n','\r') else 'P "'+bit+'"')
    return '\n'.join(out)+'\n'
wrap={'stackbased':emit}
labels={'stackbased':['Stack-based','None1 Stack-based deterministic subset / CPython WASI']}
def register(reg):
    reg('stackbased','python',['-B','/tools/atlas01c.py'],[
       ('var x\nvar y\ns x 64\npush x\nsz y\npop x\na x y x\noc x\n','A'),
       ('var n\nvar k\ns n 3\ns k 1\no n\nsu n k n\njb n 2\n','3\n2\n1\n'),
       (emit('"; What?\n\rZZ'),'"; What?\n\rZZ')],'esolangs.org/wiki/Stack-based')
