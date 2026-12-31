def collab(s):
    escapes={n:'\\x%02X'%n for n in [*range(32),34,92,126]}
    return '⎕ ← "'+s.translate(escapes)+'"\n'
def brit(s):
    assert '~' not in s and s.endswith('\n') and '\n' not in s[:-1]
    return '|~/~'+s[:-1]+'\n|~.\n|~?~10\n|~"\n|~.\n|~H\n'
def creative(s):
    assert s.endswith('\n')
    return ''.join('put rax '+line+'\nint rax 01h\n' if line else 'bl\n' for line in s[:-1].split('\n'))
wrap={'creativeasm':creative,'brit':brit,'collaborativepl':collab}
labels={'creativeasm':['CreativeASM','CreativeASM v13 register VM / CPython WASI'],
        'brit':['Brit','Brit stack and control flow subset / CPython WASI'],
        'collaborativepl':['CollaborativePL','CollaborativePL standard output expressions / CPython WASI']}
def register(reg):
    rows=[
        ('creativeasm','creative',[('put ra 6\nput rb 7\nmul ra rb eax\nint eax 01h','42\n'),
             ('put rax 3\nput rb 1\nlbl count\nint rax 01h\nsub rax rb rax\nbeqrax 0 done\njmp count\nlbl done\nhal','3\n2\n1\n'),
             ('put rax Hello\nmov rax rbx\nint rbx 01h','Hello\n')]),
        ('brit','brit',[('|~/~abc\n|~Y\n|~.','cba'),('|~?~65\n|~"\n|~.','A'),
             ('|~?~1\n|~?~0\n|~W\n|~N\n|~.','0')]),
        ('collaborativepl','collab',[('⎕ ← 3F₂₀ - 3','72'),('⎕ ← 2 + 5 × 8','42'),
             ('⎕ ← "ha" × 2 + "\\d{33}"','haha!')])]
    for name,script,tests in rows:
        s="Hello, world!\n"
        reg(name,'python',['-B','/tools/comet38a/'+script+'.py'],tests+[(wrap[name](s),s)],'esolangs.org/wiki/'+labels[name][0])
