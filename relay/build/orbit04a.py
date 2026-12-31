def encode(s):
    assert '\n' not in s and '\r' not in s
    return 'write(cln(), "'+s.replace('\\','\\\\').replace('"','\\"')+'")\nout(1, N)'
wrap={'flowuncontrolled':encode}
labels={'flowuncontrolled':['Flow Uncontrolled','Self-modifying line-store subset / CPython WASI']}
controls=[
    ('out(1)','out(1)'),
    ('write(1, 19) : write(1, read(1) + 23)\nout(1,Y)','42\n'),
    ('write(1,"ok") : write(cln()+1,"out(1,N)",read(1)="ok")\n| placeholder','ok'),
    ('write(1,"a|b:c") : write(1, "no", 1 > 3)\nwrite(2, read(1) & 8) : out(2,N)','a|b:c8'),
    (encode('hi "quote" and \\'),'hi "quote" and \\')]
def register(reg):
    reg('flowuncontrolled','python',['-B','/tools/orbit04a/interpreter.py'],controls,'esolangs.org/wiki/Flow_Uncontrolled')
