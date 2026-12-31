def disan(s):
    assert s.endswith('\n') and '"' not in s
    return ''.join('print "'+t+'"\n' for t in s[:-1].split('\n'))
wrap={'disan':disan}
labels={'disan':['Disan Count Pesudocode','Original interpreter with labels, branching and variables / CPython WASI']}
negative={'disan':('Jump to Missing','unknown label')}
def register(reg):
    reg('disan','python',['-B','/tools/comet08b/main.py'],[
       ('n ← 3\na ← 0\nStart:\n  a ← a+1\n  print a\n  If a < n:\n    Jump to Start','1\n2\n3\n'),
       ('x ← 42\nIf x is even:\n  print x + " is even!"','42 is even!\n'),
       ('a ← 2\nIf a is 3:\n  print "bad"\nprint a','2\n'),
       (disan('first\n\nsecond\n'),'first\n\nsecond\n'),
    ],'esolangs.org/w/index.php?title=Disan_Count_Pesudocode&oldid=162939')
