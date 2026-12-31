def encode(s):
    assert s.endswith('\n') and '"' not in s and '\r' not in s and '\x00' not in s
    return 'def x "'+s[:-1]+'"; print x;\n'
labels={'v3i':['V3i','Local three-variable V3i evaluator / CPython WASI']}
wrap={'v3i':encode}
tests=[
('def x 1; def y 1; loop 4; def z x+y; print z; def x y; def y z;','2\n3\n5\n8\n'),
('def x 7; if x < 5; print "small"; else; print x " apples";','7 apples\n'),
('def x 25; def y 6; print sqrt x; print x%y;','5\n1\n'),
('def y 7; # ignore this # print var y*6; end; print 1;','42\n'),
(encode('a; b\n# literal #\n'),'a; b\n# literal #\n')]
def register(reg):
    reg('v3i','python',['-B','/tools/nova29a/main.py'],tests,'esolangs.org/w/index.php?title=V3i&oldid=148321')
