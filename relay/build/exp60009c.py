import json

D = '__INSERT_TABLE__'
K = 'plain60009'
REF = 'pldb.io/concepts/plain.html'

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
    parts = []
    for i in range(0, len(s), 65536):
        parts.append('display("' + _esc(s[i:i + 65536]) + '");')
    return parts

def emit_plain(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'display(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('program Relay; begin ' + ' '.join(stmts) + ' end.\n')
    src.raw = raw
    return src

labels = {
    K: ['PLAIN', 'Wasserman 1976 interactive Pascal-family language with relations, patterns and exceptions / C17 WASI'],
}

wrap = {K: emit_plain}

tests = [
    (
        'program RelTest;\n'
        'type Emp = relation\n'
        '  id: integer;\n'
        '  name: string(20);\n'
        '  sal: integer\n'
        '  key (id)\n'
        'end;\n'
        'var e: Emp; hi: Emp;\n'
        'begin\n'
        '  insert <1, "Ada", 90> into e;\n'
        '  insert <2, "Bob", 50> into e;\n'
        '  insert <3, "Cid", 80> into e;\n'
        '  hi := select e where sal >= 80;\n'
        '  for each r in hi do\n'
        '    display(r.name, ":", r.sal, "\\n");\n'
        'end.\n',
        'Ada:90\nCid:80\n',
    ),
    (
        'program ExcTest;\n'
        'type T = relation k: integer; v: string(10) key (k) end;\n'
        'var r: T;\n'
        'begin\n'
        '  insert <1, "ok"> into r;\n'
        '  begin\n'
        '    insert <1, "dup"> into r;\n'
        '  exception\n'
        '    when constraint_violation => display("DUP;");\n'
        '  end;\n'
        '  update r set v := "new" where k = 1;\n'
        '  for each x in r do display(x.v);\n'
        'end.\n',
        'DUP;new',
    ),
    (
        'program PatTest;\n'
        'var s: string(20); p: pattern;\n'
        'begin\n'
        '  p := "#3-#4";\n'
        '  s := "555-1234";\n'
        '  if s matches p then display("MATCH") else display("NO");\n'
        'end.\n',
        'MATCH',
    ),
]

bad = {
    K: [
        'program Bad; begin x := ; end.',
        'program Bad; begin display("x"); end',
        'program Bad; begin unknown := 1; end.',
    ]
}

def register(reg):
    reg(K, 'exp60009c', [], tests, REF)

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
