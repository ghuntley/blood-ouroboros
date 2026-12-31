import json
def encode(s):
    assert s.endswith('\n')
    return ''.join('. '+json.dumps(x)+'\n' for x in s[:-1].split('\n'))
wrap={'slos':encode}
labels={'slos':['SLOS','SLOS expressions and conditional formatting subset / CPython WASI']}
controls=[
('. a=1," + ",b=2," = ",a+b','1 + 2 = 3\n'),
('x=12\n. "delta=",x-4\n. x+1','delta=8\n13\n'),
('a=0\na?. "yes":. "no"\n(a+1)?. "ok"','no\nok\n'),
(encode('Hi, a+b?\n"wow"\n'),'Hi, a+b?\n"wow"\n')]
bad=['. missing','. "unfinished','. 2+']
def register(reg):
    reg('slos','python',['-B','/tools/pulse17c/slos.py'],controls,'esolangs.org/w/index.php?title=SLOS&oldid=75041')
