def encode(s):
    assert s.endswith('\n')

    esc={i:'", ASCII '+str(i)+', "' for i in [*range(32),34,92,127]}
    esc[92]=chr(92)*2
    return 'MAIN\nDISPLAY "'+s[:-1].translate(esc)+'"\nEND MAIN\n'
wrap={'aub37':encode}
labels={'aub37':['aubit-4gl','Aubit 4GL line-mode expression and DISPLAY subset / Python WASI']}
controls=[
('MAIN\nDEFINE x INTEGER\nLET x=6*7\nDISPLAY ASCII x\nEND MAIN\n','*\n'),
('MAIN\nDEFINE s CHAR(8)\nLET s="Abc"\nDISPLAY UPSHIFT(s CLIPPED)\nEND MAIN\n','ABC\n'),
('MAIN\nDISPLAY DOWNSHIFT("ABC"), ASCII 33\nEND MAIN\n','abc!\n'),
(encode('Hi\\\n"\n'),'Hi\\\n"\n')]
negative='MAIN\nDISPLAY bad\nEND MAIN'
def register(reg):
    reg('aub37','python',['-B','/tools/comet37b/run.py'],controls,'aubit4gl.sourceforge.net/aubit4gldoc/4glreference/pages/4GLREFDISPLAY.htm')
