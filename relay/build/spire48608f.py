import re
def capui(s):
    assert s.isascii()
    code=[]
    for t in re.findall('__INSERT_TABLE__|[a-y_0-9]+|[^a-y_0-9]',s):
        if t=='__INSERT_TABLE__' or t[0] in 'abcdefghijklmnopqrstuvwxy0123456789_':code.append('['+t+']O')
        elif t=='\n':code.append('10,O')
        else:
            n=str(ord(t))
            code.append(n[0]+''.join(d+',' for d in n[1:])+'O')
    return ''.join(code)
wrap={'capui':capui}
labels={'capui':['Capuirequiem','Stack, block and string subset / CPython WASI']}
negative={'capui':('[abc','unclosed string')}
def register(reg):
    reg('capui','python',['-B','/tools/spire48608f/main.py'],[
        ('[Hello World!]O','Hello World!'),
        ('67XDO-O','*)'),
        ('[A][B]CDOO','ABAB'),
        ('[[a]O[bc]O]X!O','abc\n'),
        (capui('h [i]!\n'),'h [i]!\n')
    ],'esolangs.org/w/index.php?title=Capuirequiem&oldid=163763')
