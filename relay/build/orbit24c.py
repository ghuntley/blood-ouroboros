import re

def encode(s):
    assert s.isascii()
    code=['org 256']
    data=[]
    for i,part in enumerate(s.split('$')):
        if i:code.extend(('ld e,36','ld c,2','call 5'))
        if part:
            label='m'+str(i)
            code.extend(('ld de,'+label,'ld c,9','call 5'))
            fields=[str(ord(x)) if x[0] in '"\\' or ord(x[0])<32 or x[0]=='\x7f' else '"'+x+'"' for x in re.findall(r'[^"\\\x00-\x1f\x7f]+|[\s\S]',part)]
            data.append(label+': db '+','.join(fields)+',36')
    return '\n'.join(code+['ret']+data)+'\n'
wrap={'z80':encode}
labels={'z80':['z80','Z80 assembly symbolic CP/M subset / CPython WASI']}
controls=[
('org 256\nld a,6\nld b,6\nloop: add a,6\ndjnz loop\nld e,a\nld c,2\ncall 5\nret','*'),
('ld a,68\nloop: dec a\nld e,a\nld c,2\ncall 5\nld a,e\ncp 65\njr nz,loop\nret','CBA'),
('ld a,255\ninc a\nadd a,65\nld e,a\nld c,2\ncall 5\nret','A'),
(encode('Z80 "hello", $42!\n'),'Z80 "hello", $42!\n')]
def register(reg):
    reg('z80','python',['-B','/tools/orbit24c/z80.py'],controls,'pldb.io/concepts/z80.html')
