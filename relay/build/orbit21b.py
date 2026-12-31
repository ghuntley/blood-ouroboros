def prog(body):return '$$ MODE TUSCRIPT\n'+body+'\n'
def tu(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s
    return prog('text=*\nDATA '+s[:-1]+'\nPRINT text')
wrap={'tuscript':tu}
labels={'tuscript':['TUSCRIPT','Independent TUSCRIPT data, text and loops subset / CPython WASI']}
controls=[(prog('m=""\nLOOP n=1,3\nm=APPEND(m,"","*")\nPRINT m\nENDLOOP'),'*\n**\n***\n'),
(prog('a=6\nb=7\nc=a*b\nPRINT c'),'42\n'),
(prog('S="alphaBETA"\nl=LENGTH(s)\nPRINT CAPS(s),":",l'),'ALPHABETA:9\n'),
(prog('s="Hello "\ns1=CONCAT(s,"world")\nPRINT s1'),'Hello world\n'),
(tu('quoted "text"\n'),'quoted "text"\n')]
def register(reg):
    reg('tuscript','python',['-B','/tools/orbit21b/tu.py'],controls,'rosettacode.org/wiki/Category:TUSCRIPT')
