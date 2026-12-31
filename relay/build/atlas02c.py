def sather(s):
    assert s.isascii()
    return 'class MAIN is main is\n#OUT + "'+s.translate(str.maketrans({'\\':'\\\\','"':'\\"','\n':'\\n','\t':'\\t','\r':'\\r'}))+'";\nend; end;\n'
wrap={'sather':sather}
labels={'sather':['Sather','Sather MAIN, INT.upto! and OUT subset / CPython WASI']}
controls=[
    ('class MAIN is main is x ::= 1; loop i ::= 2.upto!(6); x := x * i; end; #OUT + x + "\\n"; end; end;','720\n'),
    ('class MAIN is main is loop j ::= 2.upto!(4); #OUT + j + "=" + (j*j) + ";"; end; end; end;','2=4;3=9;4=16;'),
    (sather('a"b\\c\t\'foo\'\n'),'a"b\\c\t\'foo\'\n')]
def register(reg):
    reg('sather','python',['-B','/tools/atlas02c/sather.py'],controls,'en.wikipedia.org/wiki/Sather')
