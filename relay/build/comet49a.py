import re
def encode(s):
    assert s.isascii()
    out=[]
    for token in re.findall(r'[^"\s]+|["\s]',s):
        if token=='\n':out.append('NLN')
        elif token==chr(34) or token.isspace() or re.fullmatch(r'[+-]?\d+',token):
            for c in token:out.extend(['SND %d 1'%ord(c),'CTA 1','OUT 1'])
        else:out.extend(['SND '+token+' 1','OUT 1'])
    return '\n'.join(out)+'\n'
wrap={'tisolang':encode}
labels={'tisolang':['TISolang','McDude73 / original 12-accumulator interpreter on Python WASI']}
controls=[
('SND Hello, 1\nSND 32 2\nSND World! 3\nCTA 2\nOUT 1\nOUT 2\nOUT 3','Hello, World!'),
('SND 4 3\nWHL AGZ 3\nOUT 3\nSUB 1 3\nEND\nAEZ 3\nNLN\nEND','4321\n'),
('SND 20 12\nSAV 12\nMUL 2 12\nADD 2 12\nOUT 12\nSWP 12\nNEG 12\nOUT 12','42-20'),
('SND A 4\nCTI 4\nADD 2 4\nCTA 4\nOUT 4','C'),
(encode('001  -5 \n\tTEXT'),'001  -5 \n\tTEXT')]
negative='SND 999 13'
def register(reg):
    reg('tisolang','python',['-B','/tools/comet49a.py'],controls,'esolangs.org/w/index.php?title=TISolang&oldid=93068')
def metta_escape(s):
    from orbit15d import metta15
    return metta15(s).replace('#',r'\u0023').replace(';',r'\u003b')
