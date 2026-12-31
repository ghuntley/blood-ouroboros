import re
def encode(s):
    code=['> be program','> view c']
    for v in re.findall(r'[^\n\r\]]+|[\n\r\]]',s):
        if v=='\n':code.append('> print linebreak')
        elif v in (']','\r'):code.extend(['> set it to '+str(ord(v)),'> print character'])
        else:code.append('> print string '+v)
    return '\n'.join(code)
wrap={'esochan':encode}
labels={'esochan':['EsoChan','Independent EsoChan story interpreter / CPython WASI']}
negative='> be program\n> unknown command'
def register(reg):
    reg('esochan','python',['-B','/tools/pulse10b/main.py'],[
        ('> be program\n> view n\n> set it to 64\n> go up 1\n> print character\n> print linebreak','A\n'),
        ('> be program\n> view x\n> set it to 3\n> print string *\n> go down 1\n> ifnot 0\n> goto 4','***'),
        ('> be program\n> freeze program\n> print string bad\n> be program\n> print string ok','ok'),
        (encode('hi ] there\n'),'hi ] there\n')
    ],'esolangs.org/w/index.php?title=EsoChan&oldid=122337')
