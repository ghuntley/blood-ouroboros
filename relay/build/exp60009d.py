import json

D = '__INSERT_TABLE__'
K = 'aldat60009'
REF = 'pldb.io/concepts/aldat.html'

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
        parts.append('pr "' + _esc(s[i:i + 65536]) + '";')
    return parts

def emit_aldat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'pr <<<{D}>>>;'] + _emit_chunks(post)
    src = Source(' '.join(stmts) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['Aldat', 'Merrett McGill relational and domain algebra database language / C17 WASI'],
}

wrap = {K: emit_aldat}

tests = [
    (
        'relation Items(Qty, Price) <- { (2, 5), (3, 10) };\n'
        'Items2 <- [let Cost be Qty * Price] in Items;\n'
        'Total <- [red + of Cost] in Items2;\n'
        'pr Total;\n',
        '40\n',
    ),
    (
        'relation Emp(Dept, Name, Sal) <- { ("Eng", "Ada", 90), ("Sales", "Bob", 50), ("Eng", "Cid", 80) };\n'
        'EngNames <- Emp { Dept = "Eng" and Sal >= 80 } (Name, Sal);\n'
        'pr EngNames;\n',
        'Ada 90\nCid 80\n',
    ),
    (
        'relation A(Id, X) <- { (1, 10), (2, 20) };\n'
        'relation B(Id, Y) <- { (1, 3), (2, 7) };\n'
        'comp Sum(p, q) { p + q }\n'
        'C <- A ijoin B;\n'
        'D <- [let Z be Sum(X, Y)] in C;\n'
        'pr D (Id, Z);\n',
        '1 13\n2 27\n',
    ),
]

bad = {
    K: [
        'relation Bad(A) <- { (1, 2) };',
        'pr UnknownRel;',
        'let x be ;',
    ]
}

def register(reg):
    reg(K, 'exp60009d', [], tests, REF)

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
