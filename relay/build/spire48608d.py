def meq08(s):
    assert '"' not in s and s.endswith('\n') and '\r' not in s
    return ''.join('msg="'+v+'"\nprint msg\n' for v in s[:-1].split('\n'))
wrap={'meq08':meq08}
labels={'meq08':['M==','Maximum-comparison interpreter / CPython WASI']}
negative={'meq08':('if m== 1 2 2\n{\nprint a','unclosed block')}
def register(reg):
    reg('meq08','python',['-B','/tools/spire48608d/main.py'],[
        ('a="fly"\nb="paper"\nc=a+b\nprint c','flypaper\n'),
        ('if m== 12 13 13\n{\na="success"\nprint a\n}','success\n'),
        ('x=3\nwhile m== x 1 x\n{\nprint x\nx=x-1\n}','3\n2\n1\n'),
        (meq08('A\nB\n'),'A\nB\n')
    ],'esolangs.org/w/index.php?title=M%3D%3D&oldid=59441')
