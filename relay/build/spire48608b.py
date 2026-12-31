def eisor(s):
    assert s.endswith('\n') and not set(s)&set('()\r')
    return '#Main\n'+''.join('('+t+')' for t in s[:-1].split('\n'))+'/\n'
wrap={'eisor':eisor}
labels={'eisor':['EIsor','Named program and component-count interpreter / CPython WASI']}
negative={'eisor':('#Main\n(open','unclosed component')}
def register(reg):
    reg('eisor','python',['-B','/tools/spire48608b/main.py'],[
       ('#HW\n(Hello, World!)/','Hello, World!\n'),
       ('#Start\n_Red_Red<7>\n#Red\n(x)/','x\nx\n7'),
       ('#Q1\n(#Q1)@Q1','#Q1\n(#Q1)@Q1'),
       ('#Main\n<[A]Words>\n#Words\n(AAB)','2'),
       (eisor('first\nsecond\n'),'first\nsecond\n')
    ],'esolangs.org/w/index.php?title=EIsor&oldid=171074')
