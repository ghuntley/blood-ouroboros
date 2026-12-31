def emit(s):
    assert s.isascii()
    esc={i:'^'+chr(64+i) for i in range(1,27)}
    esc.update({94:'^^',34:'^"'})
    import re
    body=[]
    for chunk in re.findall(r'[\x00\x1b-\x1f\x7f]|[^\x00\x1b-\x1f\x7f]+',s):
        if ord(chunk[0]) in (0,27,28,29,30,31,127):
            body.append('ChOut(0,'+str(ord(chunk))+')')
        else:
            body.append('Text(0,"'+chunk.translate(esc)+'")')
    return 'code Text=12,ChOut=8;\nbegin\n'+';\n'.join(body)+'\nend\n'
wrap={'xpl0':emit}
labels={'xpl0':['XPL0','XPL0 integer and code intrinsic subset / CPython WASI']}
def register(reg):
    reg('xpl0','python',['-B','/tools/atlas01b.py'],[
        ('code Put=8; integer I; begin I:= $41; repeat Put(0,I); I:=I+1 until I=^D end','ABC'),
        ('code IntOut=11, CrLf=9; integer A,B; begin A:=7; B:=3; IntOut(0,A*B+2); CrLf(0) end','23\r\n'),
        (emit('A "^"\\\t\n'),'A "^"\\\t\n')],'www.xpl0.org/manual.pdf')
