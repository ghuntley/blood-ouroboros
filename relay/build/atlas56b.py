def foscode(s):
    assert s.endswith('\n')
    return ''.join('repeat '+line+'\n' for line in s[:-1].split('\n'))
wrap={'foscode':foscode}
labels={'foscode':['FOSCode','Stack, queue and mem register interpreter / Python WASI']}
def register(reg):
    reg('foscode','python',['-B','/tools/atlas56b/run.py'],[
        ('push 6 7\nmult-s\npop\n','42'),
        ('push 67 65\ns-q\nenqueue 66\ns-q\ndequeue-a 3\n','ABC'),
        ('mem-set 3\nmem-sqr\nmem-dec\nmem>stack\npop\n','8'),
        ('push 0 1 1\nrepeat hi\nif-s -2 1\n','hi\nhi\nhi\n'),
        ('push 48 57\nsub-s\npop\nexit\nrepeat no\n','9'),
        (foscode('quotes " and spaces\n\n'),'quotes " and spaces\n\n')
    ],'esolangs.org/w/index.php?title=FOSCode&oldid=94951')
