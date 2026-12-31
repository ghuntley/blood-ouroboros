def aya(s):
    assert s.endswith('\n') and '"""' not in s and not s[:-1].endswith('"')
    return '{:P}:emit; """'+s[:-1].replace('\\','\\\\')+'""" emit\n'
wrap={'aya':aya}
labels={'aya':['Aya','Independent Aya scalar and block interpreter']}
def register(reg):
    reg('aya','python',['-B','/tools/orbit14f/main.py'],[
        ('{2*}:double; 21 double :P','42\n'),
        ('"Hello" :first; "World!" :snd; first " " + snd + :P','Hello World!\n'),
        ('{a b, a b -}:difference; 12 5 difference :P','7\n'),
        ('3:n; {n :P}:show; show 6:n; show','3\n6\n'),
        (aya('x\\n\n$quote" here\n'),'x\\n\n$quote" here\n')
    ],'github.com/nick-paul/aya-lang/tree/121f3ebab59e384443f54b287c2b638dda633fcf')
