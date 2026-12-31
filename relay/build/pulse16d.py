import re
def encode(t):
    assert t.isascii() and '\r' not in t
    if t.count('|')<t.count('>'):
        return ''.join('z9997p' if x=='"' else '||<|>P' if x=='|' else '|'+x+'|P' for x in re.findall('[^"|]+|["|]',t))+'E\n'
    return ''.join('z9997p' if x=='"' else '|>|P' if x=='>' else '||<'+x+'>P' for x in re.findall('[^">]+|[">]',t))+'E\n'
wrap={'turi':encode}
labels={'turi':['Turi','Independent deterministic accumulator and string subset / CPython WASI']}
controls=[('99999992p1pE','AB'),('|a|<bc>P|x|PE','abcx'),('2shh9999999pE','A'),('99999992ccnpE','A'),(encode('a">|\n'),'a">|\n')]
negative='|unterminated'
def register(reg):reg('turi','python',['-B','/tools/pulse16d/turi.py'],controls,'esolangs.org/wiki/Turi')
