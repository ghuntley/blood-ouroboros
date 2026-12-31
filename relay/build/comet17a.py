def encode(s):
    assert not any(c in s for c in '；。」「') and s.endswith('\n') and '\r' not in s
    return ''.join('話「'+line+'」；' for line in s[:-1].split('\n'))+'完。\n'
wrap={'cantonese':encode}
labels={'cantonese':['Cantonese','Cantonese control-flow subset / CPython WASI']}
controls=[
('甲係一；只要甲小於四，話甲，甲係甲加一；完。','1\n2\n3\n'),
('甲係十五；如果甲取模三等於零就話「yes」；否則就話「no」；完。','yes\n'),
('甲係一；如果甲唔小於二，話「big」；否則，話「small」；完。','small\n'),
(encode('Hi! \n\nA\n'),'Hi! \n\nA\n')]
bad=['話乙；完。','甲係；完。','如果堅；完。']
def register(reg):
    reg('cantonese','python',['-B','/tools/comet17a/canto.py'],controls,'esolangs.org/w/index.php?title=Cantonese&oldid=129744')
