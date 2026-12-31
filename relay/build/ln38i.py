"""Ioke message chains, using Text literals with octal escapes."""
def encode(s):
    assert s.isascii()
    escape={n:'\\%03o'%n for n in [*range(32),34,35,92,127]}
    return ''.join('relayText = "'+s[i:i+8192].translate(escape)+'"\nrelayText print\n' for i in range(0,len(s),8192))
wrap={'ioke':encode}
labels={'ioke':['Ioke','Ioke Text and Number message subset / CPython WASI']}
controls=[
('x = "  ABCdef  " trim lower\nx capitalize println\nx length println\n','Abcdef\n6\n'),
('65 char lower print\n66 char print\n10 char print\n','aB\n'),
('s = "aBc" upper\ns print\ns lower println\n','ABCabc\n'),
(encode('Hi "there"\\#{n}\nX'),'Hi "there"\\#{n}\nX')]
def register(reg):
    reg('ioke','python',['-B','/tools/ln38i/ioke.py'],controls,'github.com/olabini/ioke/tree/c5f345b3983a95f3e5725d07ff5b4e02afc860e4')
