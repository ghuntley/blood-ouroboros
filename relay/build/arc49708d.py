D='__INSERT_TABLE__'
def spad08(s):
    assert s.endswith('Ｍ')
    out=D.join(t[::-1] for t in reversed(s[:-1].split(D)))
    return 'concat(reverse("'+out.replace('"','_"')+'"),string(char(65325)))\n'
wrap={'spad08':spad08}
labels={'spad08':['SPAD','String and integer expression evaluator / CPython WASI']}
negative={'spad08':('char("abc")','one character')}
def register(reg):
    reg('spad08','python',['-B','/tools/arc49708d/main.py'],[
        ('concat(reverse("tac"),string(char(33)))','cat!'),
        ('ord(char("A")) + 3 * 2','71'),
        ('upperCase("hello")','HELLO'),
        ('#reverse("abc")','3')
    ],'rosettacode.org/wiki/ABC_problem?oldid=423546#SPAD')
