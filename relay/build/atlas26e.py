"""CLEAR by Representativeofpeace, Esolang revision 187948."""
esc={ord(c):'\\'+v for c,v in zip("\\'\n\r\t","\\'nrt")}
esc[34]=r'\042'
def encode(s):
    assert s.isascii()
    return "~('"+s.translate(esc)+"')*\n"
wrap={'clear':encode}
labels={'clear':['CLEAR','Independent CLEAR register and arithmetic interpreter / CPython WASI']}
controls=[
    ('$"sides" = (6)*\n~(("sides"*7))*\n','42'),
    ('(2^5+10) /> "out"*\n~("out")*\n','42'),
    ('$"a"-|7,8,9|*\n"a"-|1| = (4)*\n~("a"-|1|)*\n','4'),
    ("~('ab')<3*\n",'ababab'),
    (encode("Line 1\n'Q' \"w\"\\\n"),"Line 1\n'Q' \"w\"\\\n")]
def register(reg):
    reg('clear','python',['-B','/tools/atlas26e/clear.py'],controls,'esolangs.org/wiki/CLEAR')
