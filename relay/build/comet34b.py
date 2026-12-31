import re
def encode(s):
    # A missing dictionary entry produces the empty string after a literal slash.
    s=s.replace('"','\\"')
    s=re.sub(r'\\(?=[0-9]|__INSERT_TABLE__|\Z)',lambda m:'\\\\0"|"";print "',s)
    return '=main!\nprint "'+s+'"|"";'
wrap={'twokwlang':encode}
labels={'twokwlang':['2KWLang','2KWLang virtual files, imports and expression interpreter / CPython WASI']}
controls=[
('=calc!\nprint 2+3*4; print (2+3)*4; print 1+2==3;','14\n20\n1\n'),
('=start!\nprint "Hi "|""; import "next";print "end";\n=next\nprint "friend";import "absent";print 99;','Hi friend\nend\n'),
('=a!\nprint 42 | "" > "x"; print import print "x"; print "A"=="B";','42\n0\n'),
(encode('x\\0 "hi" \\'), 'x\\0 "hi" \\')]
def register(reg):
 reg('twokwlang','python',['-B','/tools/comet34b/run.py'],controls,'esolangs.org/w/index.php?title=2KWLang&oldid=143148')
