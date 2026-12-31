def emit(s):
    assert s.isascii()
    return 'print('+repr(s).replace('[',r'\x5b').replace(']',r'\x5d')+')\n[smooth]\n'
wrap={'simplcord':emit}
labels={'simplcord':['Simpl (Cordership)','Cordership Simpl statements and expressions / CPython WASI']}
def register(reg):
    reg('simplcord','python',['-B','/tools/pulse18a/run.py'],[
        ('a = 2\nloop 4:\n    a *= 2\nprint(a)','32\n'),
        ('a = []\nloop all n in range(1, 6):\n    check if n % 2 == 1:\n        add (n) to list (a)\nprint(list add (a))','9\n'),
        ('def square(n):\n    out n * n\nprint(square(6))','36\n'),
        ('print(5!)\n[smooth]\nprint(char(65))','120A\n'),
        (emit('hi [ ] "abc" \\\n'),'hi [ ] "abc" \\\n')],'esolangs.org/w/index.php?title=Simpl_(Cordership)&oldid=208895')
