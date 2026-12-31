def supercollider(s):
    assert s.isascii() and not any(ord(c)<32 and c not in '\n\t\r' for c in set(s))
    return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')+'".post;\n'
wrap={'supercollider':supercollider}
labels={'supercollider':['SuperCollider','sclang language expression and posting subset / CPython WASI']}
controls=[
('var x = 2 + 3 * 4; x.postln; (2 + (3 * 4)).post;', '20\n14'),
('var text = "aBc"; (text.toUpper ++ text.reverse.toLower).postln; text.size.post;','ABCcba\n3'),
('(-6).abs.squared.postln; (3.cubed + 5).post;', '36\n32'),
(supercollider('x\n"\\c"\r\t'),'x\n"\\c"\r\t')]
def register(reg):
    reg('supercollider','python',['-B','/tools/atlas06c/sclang.py'],controls,'github.com/supercollider/supercollider/tree/9311a66ebeb36a9db20ac22c2a973710e89eb0ca')
