import json
def emit(text):
    assert text.endswith('\n')
    esc={ord(c):r'\x%02x'%ord(c) for c in '.=*+<>!'}
    s=json.dumps(text[:-1],ensure_ascii=True)[1:-1].replace('\\"',r'\x22').translate(esc).replace('else if',r'else\x20if')
    return 'p("'+s+'")\n'
labels={'simplify':['Simplify','Simplify control flow and functions / CPython WASI']}
wrap={'simplify':emit}
tests=[
('x=6^2\\p(x+6)','42\n'),
('f|j|n|?(1,4):\\ p(j)','1\n2\n3\n'),
('d|sq(x):\\ r|x^2\\p(sq(9))','81\n'),
('x=3\\w|x>0:\\ p(x)\\ x=x-1','3\n2\n1\n'),
('*comment*i|F:\\ p(3)\\e:\\ p(4)','4\n'),
(emit('¡x\\"!.<*>+\nY\n'),'¡x\\"!.<*>+\nY\n')]
def register(reg):
    reg('simplify','python',['-B','/tools/pulse15a/simplify.py'],tests,'esolangs.org/w/index.php?title=Simplify&oldid=121320')
