import json

D = '__INSERT_TABLE__'
K = 'cqlpp61020'
REF = 'pldb.io/concepts/cqlpp.html'

class Source(str):
    pass

def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)

def _emit_chunks(s):
    return [f'PRINT "{_esc(s[i:i + 65536])}";' for i in range(0, len(s), 65536)]

def emit_cqlpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'PRINT <<<{D}>>>;'] + _emit_chunks(post)
    src = Source(' '.join(stmts) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['CQL++', 'Dar, Gehani & Jagadish 1992 AT&T Ode object-oriented SQL with classes, paths and methods / CPython WASI'],
}

wrap = {K: emit_cqlpp}

tests = [
    (
        'CREATE CLASS Employee (\n'
        '  name CHAR(30),\n'
        '  sal INT,\n'
        '  INT computeBonus() { return sal / 10; }\n'
        ');\n'
        'INSERT INTO Employee VALUES ("Ada", 2000);\n'
        'INSERT INTO Employee VALUES ("Bob", 800);\n'
        'INSERT INTO Employee VALUES ("Cid", 1500);\n'
        'SELECT e.name, e.computeBonus() FROM Employee e WHERE e.computeBonus() > 100 ORDER BY e.sal DESC;\n',
        'Ada 200\nCid 150\n',
    ),
    (
        'CREATE CLASS Person ( name CHAR(20), INT tag() { return 1; } );\n'
        'CREATE CLASS Manager : Person ( level INT, INT tag() { return level * 10; } );\n'
        'INSERT INTO Manager VALUES ("Eva", 3);\n'
        'SELECT m.name, m.tag() FROM Manager m;\n',
        'Eva 30\n',
    ),
    (
        'CREATE CLASS Dept ( title CHAR(20), budget INT );\n'
        'CREATE CLASS Staff ( name CHAR(20), dept Dept );\n'
        'INSERT INTO Dept VALUES ("Core", 900);\n'
        'INSERT INTO Dept VALUES ("Ops", 300);\n'
        'INSERT INTO Staff VALUES ("Lin", "Core");\n'
        'INSERT INTO Staff VALUES ("Max", "Ops");\n'
        'SELECT s.name, s.dept.title FROM Staff s WHERE s.dept.budget >= 500;\n',
        'Lin Core\n',
    ),
]

bad = {
    K: [
        'SELECT x FROM MissingClass x;',
        'CREATE CLASS A ( x INT ); INSERT INTO A VALUES (1, 2);',
        'SELECT FROM A;',
    ]
}

def register(reg):
    reg(K, 'python', ['-B', '/tools/exp61020b.py', K], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.replaceAll({json.dumps(mark)}, d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
