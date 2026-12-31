def oldgamma(s):
    assert s.endswith('\n')
    return ''.join('write '+row+'\n' for row in s[:-1].split('\n'))
wrap={'oldgamma':oldgamma}
labels={'oldgamma':['Old GammaScript','Unname4798 / independent Python interpreter']}
negative={'oldgamma':'if b = b then:\nif a = a then:\nwrite bad'}
def register(reg):
    reg('oldgamma','python',['-B','/tools/comet07b/main.py'],[
        ('write Hello, World!','Hello, World!\n'),
        ('create var x is 42\nif x = 42 then:\nshow x\nif x = 0 then:\nwrite bad','42\n'),
        ("don't execute show bad\ncreate var greeting is Hello there\nshow greeting",'Hello there\n'),
        (oldgamma('A "quoted" word\n\nB\n'),'A "quoted" word\n\nB\n')
    ],'esolangs.org/w/index.php?title=Old_GammaScript&oldid=149019')
