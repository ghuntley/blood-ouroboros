import json

D = '__INSERT_TABLE__'
K = 'sqr69030'
REF = 'en.wikipedia.org/wiki/SQR'

class Source(str):
    pass

def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == "'": out.append("\\'")
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif o == 0: out.append('\\0')
        elif 32 <= o <= 126: out.append(ch)
        else: out.append(f'\\x{o:02x}')
    return ''.join(out)

def _emit_chunks(s):
    return [f"  WRITE_RAW '{_esc(s[i:i + 65536])}'" for i in range(0, len(s), 65536)]

def emit_sqr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    lines = ['BEGIN-PROGRAM'] + _emit_chunks(pre) + [f'  WRITE_RAW <<<{D}>>>'] + _emit_chunks(post) + ['END-PROGRAM']
    src = Source('\n'.join(lines) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['SQR', '1980 Structured Query Reporter procedural SQL & reporting language (BEGIN-PROGRAM/PROCEDURE/SELECT/SQL, LET, SHOW) / CPython WASI'],
}

wrap = {K: emit_sqr}

tests = [
    (
        'BEGIN-PROGRAM\n'
        '  LET #sum = 0\n'
        '  LET #i = 1\n'
        '  WHILE #i <= 5\n'
        '    ADD #i TO #sum\n'
        '    ADD 1 TO #i\n'
        '  END-WHILE\n'
        '  SHOW \'Sum=\' || TO_CHAR(#sum)\n'
        'END-PROGRAM\n',
        'Sum=15\n',
    ),
    (
        'BEGIN-PROGRAM\n'
        '  BEGIN-SQL\n'
        '    CREATE TABLE items (id INT, name VARCHAR, qty INT)\n'
        '  END-SQL\n'
        '  BEGIN-SQL\n'
        '    INSERT INTO items (id, name, qty) VALUES (1, \'bolt\', 12)\n'
        '  END-SQL\n'
        '  BEGIN-SQL\n'
        '    INSERT INTO items (id, name, qty) VALUES (2, \'nut\', 5)\n'
        '  END-SQL\n'
        '  BEGIN-SELECT\n'
        '    name\n'
        '    qty\n'
        '  FROM items\n'
        '  WHERE &qty > 8\n'
        '    SHOW &name &qty\n'
        '  END-SELECT\n'
        'END-PROGRAM\n',
        'bolt 12\n',
    ),
    (
        'BEGIN-PROCEDURE DoubleIt(#x)\n'
        '  MULTIPLY 2 TIMES #x\n'
        '  LET #res = #x\n'
        'END-PROCEDURE\n'
        'BEGIN-PROGRAM\n'
        '  DO DoubleIt(21)\n'
        '  IF #res = 42\n'
        '    PRINT \'OK=42\' (1, 1, 10)\n'
        '  ELSE\n'
        '    SHOW \'BAD\'\n'
        '  END-IF\n'
        'END-PROGRAM\n',
        'OK=42\n',
    ),
]

bad = {
    K: [
        'BEGIN-PROGRAM\n  STOP\nEND-PROGRAM\n',
        'BEGIN-PROGRAM\n  LET #x = 1 / 0\nEND-PROGRAM\n',
        'BEGIN-PROCEDURE OnlyProc\n  SHOW \'x\'\nEND-PROCEDURE\n',
    ]
}

def register(reg):
    reg(K, 'python', ['-B', '/tools/exp69030b.py', K], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.split({json.dumps(mark)}).join(d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
