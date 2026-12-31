from json import dumps
def encode(s):
    if s.endswith("\n"):return "pasteln("+dumps(s[:-1],ensure_ascii=False)+")\n"
    return 'string message = '+dumps(s,ensure_ascii=False)+'\npaste(message)\n'
wrap={'stitchii':encode}
labels={'stitchii':['Stitchii','Typed scalar and homogeneous list subset / Python WASI']}
controls=[
('int value = 8\nfloat jellyfish = 0.5\npaste(value * jellyfish)\npasteln(value * value)','4.064.0\n'),
('chmra dynamic = “hi”\ndynamic = 12\npaste(dynamic + 5)','17'),
('int values = []\nvalues.append(9)\nvalues.append(10)\nvalues.combine()\npaste(values)','[19]'),
('const word = "ha"\nstring msg = word + word\npasteln(msg)','haha\n'),
(encode('A "B" C\n'),'A "B" C\n')]
negative='int list = []\nlist.append("Clover")'
def register(reg):reg('stitchii','python',['-B','/tools/pulse49b.py'],controls,'esolangs.org/w/index.php?title=Stitchii&oldid=163783')
