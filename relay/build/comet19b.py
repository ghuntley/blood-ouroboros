def encode(s):
    assert s.isascii() and s.endswith('\n')
    lines=['PROC Main()']
    for l in s[:-1].split('\n'):
        parts=l.split('"')
        for part in parts[:-1]:
            if part:lines.append('Print("'+part+'")')
            lines.append('Put(34)')
        lines.append('PrintE("'+parts[-1]+'")')
    return ' '.join(lines)+' RETURN\n'
wrap={'action19':encode}
labels={'action19':['Action!','Atari integer and procedure subset / CPython WASI']}
controls=[
 ('PROC Main() CARD i,n n=0 FOR i=1 TO 6 DO n=n+i OD PrintCE(n) RETURN','21\n'),
 ('PROC Main() BYTE n n=250+9 PrintB(n) RETURN','3'),
 ('PROC Main() INT a a=-6*7 PrintIE(a) Put(65) RETURN','-42\nA'),
 (encode('Hi "there"\n\n'),'Hi "there"\n\n')]
reject='PROC Main() bad=6 RETURN'
def register(reg):reg('action19','python',['-B','/tools/comet19b/action.py'],controls,'www.noniandjim.com/Jim/atari/ACTION_Reference_Manual-Def_Ed.pdf')
