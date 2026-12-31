import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_occam3(raw):
    left, right = raw.split(D)
    parts = ['SEQ\n']
    for ch in _chunk(left):
        parts.append('  out.string("' + _esc_dq(ch) + '")\n')
    parts.append('  out.string("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  out.string("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'occam362029')


def emit_matita(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('#print "' + _esc_dq(ch) + '".\n')
    parts.append('#print "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('#print "' + _esc_dq(ch) + '".\n')
    return _make_source(raw, ''.join(parts), 'matita62029')


def emit_mql(raw):
    left, right = raw.split(D)
    items = [json.dumps(ch) for ch in _chunk(left)]
    items.append('"' + D + '"')
    items.extend(json.dumps(ch) for ch in _chunk(right))
    text = '{"query":{"type":"/type/raw","value":[' + ','.join(items) + ']}}\n'
    return _make_source(raw, text, 'mql62029')


def emit_openrc(raw):
    left, right = raw.split(D)
    parts = ['#!/sbin/openrc-run\nstart() {\n']
    for ch in _chunk(left):
        parts.append('  printf "%s" "' + _esc_dq(ch) + '"\n')
    parts.append('  printf "%s" "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  printf "%s" "' + _esc_dq(ch) + '"\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'openrc62029')


def emit_relix(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('display "' + _esc_dq(ch) + '";\n')
    parts.append('display "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('display "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'relix62029')


def emit_logres(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'logres62029')


def emit_macrosap(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('PRT "' + _esc_dq(ch) + '"\n')
    parts.append('PRT "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('PRT "' + _esc_dq(ch) + '"\n')
    parts.append('HTR\n')
    return _make_source(raw, ''.join(parts), 'macrosap62029')


def emit_rapt(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('EMIT "' + _esc_dq(ch) + '";\n')
    parts.append('EMIT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('EMIT "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'rapt62029')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'occam362029': emit_occam3,
    'matita62029': emit_matita,
    'mql62029': emit_mql,
    'openrc62029': emit_openrc,
    'relix62029': emit_relix,
    'logres62029': emit_logres,
    'macrosap62029': emit_macrosap,
    'rapt62029': emit_rapt,
}

SPECS = {
    'occam362029': (
        'occam 3',
        'CSP concurrent SEQ/PAR processes, channels, PROC and MODULE encapsulation / CPython WASI',
        'en.wikipedia.org/wiki/Occam_(programming_language)',
        [
            (
                'CHAN OF INT c:\n'
                'INT res:\n'
                'SEQ\n'
                '  PAR\n'
                '    c ! 42\n'
                '    c ? res\n'
                '  out.int(res)\n'
                '  out.nl()\n',
                '42\n',
            ),
            (
                'INT i, sum:\n'
                'SEQ\n'
                '  i := 1\n'
                '  sum := 0\n'
                '  WHILE i <= 4\n'
                '    SEQ\n'
                '      sum := sum + i\n'
                '      i := i + 1\n'
                '  out.int(sum)\n'
                '  out.nl()\n',
                '10\n',
            ),
            (
                'PROC show(VAL INT x)\n'
                '  SEQ\n'
                '    out.string("V=")\n'
                '    out.int(x * 3)\n'
                '    out.nl()\n'
                ':\n'
                'SEQ\n'
                '  show(7)\n',
                'V=21\n',
            ),
            (
                emit_occam3('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'CHAN OF INT c:\nINT x:\nPAR\n  c ? x\n',
    ),
    'matita62029': (
        'Matita',
        'Calculus of Inductive Constructions definitions, inductive types and pattern matching / CPython WASI',
        'en.wikipedia.org/wiki/Matita',
        [
            (
                'set "baseuri" "cic:/matita/demo/".\n'
                'inductive nat : Type := | O : nat | S : nat -> nat.\n'
                'let rec add n m := match n with | O => m | S k => S (add k m).\n'
                '#eval add (S (S O)) (S O).\n',
                'S (S (S O))\n',
            ),
            (
                'inductive list : Type := | Nil : list | Cons : nat -> list -> list.\n'
                'inductive nat : Type := | O : nat | S : nat -> nat.\n'
                'let rec len xs := match xs with | Nil => O | Cons h t => S (len t).\n'
                '#eval len (Cons O (Cons (S O) Nil)).\n',
                'S (S O)\n',
            ),
            (
                'definition mul2 (x : nat) := x + x.\n'
                '#eval mul2 21.\n',
                '42\n',
            ),
            (
                emit_matita('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'inductive nat : Type := | O : nat.\n#eval match O with | S x => O.\n',
    ),
    'mql62029': (
        'Metaweb Query Language',
        'Freebase JSON graph query language with type constraints, projections, sort and limit / CPython WASI',
        'en.wikipedia.org/wiki/Metaweb_Query_Language',
        [
            (
                json.dumps({
                    'data': [
                        {'type': '/music/artist', 'name': 'The Police', 'album': ['Outlandos', 'Synchronicity']},
                        {'type': '/music/artist', 'name': 'Rush', 'album': ['2112']},
                    ],
                    'query': {'type': '/music/artist', 'name': 'The Police', 'album': []},
                }),
                '{"result": {"album": ["Outlandos", "Synchronicity"], "name": "The Police", "type": "/music/artist"}}\n',
            ),
            (
                json.dumps({
                    'data': [
                        {'type': '/film/film', 'name': 'B', 'year': 2002},
                        {'type': '/film/film', 'name': 'A', 'year': 1999},
                        {'type': '/film/film', 'name': 'C', 'year': 2005},
                    ],
                    'query': [{'type': '/film/film', 'name': None, 'sort': 'name', 'limit': 2}],
                }),
                '{"result": [{"name": "A", "type": "/film/film"}, {"name": "B", "type": "/film/film"}]}\n',
            ),
            (
                json.dumps({
                    'data': [
                        {'type': '/people/person', 'name': 'Ada', 'born': {'place': 'London', 'year': 1815}},
                    ],
                    'query': {'type': '/people/person', 'name': 'Ada', 'born': {'place': None}},
                }),
                '{"result": {"born": {"place": "London"}, "name": "Ada", "type": "/people/person"}}\n',
            ),
            (
                emit_mql('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '{"data": [], "query": {"type": "/missing", "name": null}}',
    ),
    'openrc62029': (
        'OpenRC runscript',
        'OpenRC service init script with depend(), start(), ebegin/eend and shell variables / CPython WASI',
        'github.com/OpenRC/openrc',
        [
            (
                '#!/sbin/openrc-run\n'
                'RC_SVCNAME="sshd"\n'
                'depend() {\n'
                '  need net\n'
                '  after firewall\n'
                '}\n'
                'start() {\n'
                '  ebegin "Starting ${RC_SVCNAME}"\n'
                '  true\n'
                '  eend $?\n'
                '}\n',
                ' * Starting sshd ...\n [ ok ]\n',
            ),
            (
                '#!/sbin/openrc-run\n'
                '# @action depend\n'
                'depend() {\n'
                '  need localmount\n'
                '  use logger\n'
                '  provide net\n'
                '}\n',
                'need: localmount\nuse: logger\nprovide: net\n',
            ),
            (
                '#!/sbin/openrc-run\n'
                'description="Worker"\n'
                'start() {\n'
                '  einfo "${description} ready"\n'
                '}\n',
                ' * Worker ready\n',
            ),
            (
                emit_openrc('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '#!/sbin/openrc-run\nstart() {\n  false\n  eend $? "failed"\n}\n',
    ),
    'relix62029': (
        'Relix',
        'Merrett Aldat relational algebra with [proj] where (...) in, ijoin and ujoin / CPython WASI',
        'pldb.io/concepts/relix.html',
        [
            (
                'relation Training(ENo, CNo) <- {(101, 314), (102, 200), (103, 314)};\n'
                'R <- [ENo] where (CNo = 314) in Training;\n'
                'pr R;\n',
                'ENo\n101\n103\n',
            ),
            (
                'relation Emp(ENo, Name) <- {(101, "Ada"), (102, "Bob")};\n'
                'relation Dept(ENo, DeptName) <- {(101, "Research")};\n'
                'J <- [Name, DeptName] in (Emp ijoin Dept);\n'
                'pr J;\n',
                'Name|DeptName\nAda|Research\n',
            ),
            (
                'relation A(X) <- {(1), (2)};\n'
                'relation B(X) <- {(2), (3)};\n'
                'pr (A ujoin B);\n',
                'X\n1\n2\n3\n',
            ),
            (
                emit_relix('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'pr MissingRel;\n',
    ),
    'logres62029': (
        'Logres',
        'Deductive object-oriented database with classes, inheritance, dot navigation and rules / CPython WASI',
        'pldb.io/concepts/logres.html',
        [
            (
                'class person(name, age);\n'
                'class employee isa person(dept);\n'
                'object employee(e1, "Alice", 30, "Eng");\n'
                'object employee(e2, "Bob", 25, "Sales");\n'
                'rule eng_names(N) <- employee(X), X.dept = "Eng", X.name = N;\n'
                'query eng_names(N);\n',
                'eng_names(Alice)\n',
            ),
            (
                'class person(name);\n'
                'class student isa person(gpa);\n'
                'object person(p1, "Zoe");\n'
                'object student(s1, "Max", 4);\n'
                'rule all_people(N) <- person(X), X.name = N;\n'
                'query all_people(N);\n',
                'all_people(Max)\nall_people(Zoe)\n',
            ),
            (
                'class node(lbl);\n'
                'object node(n1, "A");\n'
                'object node(n2, "B");\n'
                'rule edge(n1, n2) <- node(n1), node(n2);\n'
                'query edge(n1, X);\n',
                'edge(n1, n2)\n',
            ),
            (
                emit_logres('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'object unknown_class(o1, 1);\n',
    ),
    'macrosap62029': (
        'Macro SAP',
        'IBM 704 SHARE Symbolic Assembly Program with MACRO/ENDM, CLA/ADD/MPY/STO and two-pass labels / CPython WASI',
        'en.wikipedia.org/wiki/SHARE_Assembly_Program',
        [
            (
                'MACRO SUM2 A,B\n'
                '  CLA A\n'
                '  ADD B\n'
                'ENDM\n'
                '  SUM2 X,Y\n'
                '  PRN\n'
                '  HTR\n'
                'X: DEC 19\n'
                'Y: DEC 23\n',
                '42\n',
            ),
            (
                '  CLA N\n'
                'LOOP: TZE DONE\n'
                '  STO TMP\n'
                '  ADD SUM\n'
                '  STO SUM\n'
                '  CLA TMP\n'
                '  SUB ONE\n'
                '  TRA LOOP\n'
                'DONE: CLA SUM\n'
                '  PRN\n'
                '  HTR\n'
                'N: DEC 4\n'
                'ONE: DEC 1\n'
                'SUM: DEC 0\n'
                'TMP: DEC 0\n',
                '10\n',
            ),
            (
                '  PRT MSG\n'
                '  HTR\n'
                'MSG: BCI "IBM704\\n"\n',
                'IBM704\n',
            ),
            (
                emit_macrosap('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '  CLA MISSING_LABEL\n  HTR\n',
    ),
    'rapt62029': (
        'RAPT',
        'Edinburgh object-level robot assembly language with BODY, FEATURE, FITS/AGAINST constraint solving / CPython WASI',
        'www.ijcai.org/Proceedings/79-2/Papers/046.pdf',
        [
            (
                'BODY SHAFT 10 20 30;\n'
                'FEATURE SHAFT.AXIS CYLINDER 0 0 0 0 0 1;\n'
                'FEATURE SHAFT.LIP PLANE 0 0 5 0 0 1;\n'
                'BODY BEARING 0 0 0;\n'
                'FEATURE BEARING.HOLE CYLINDER 0 0 0 0 0 1;\n'
                'FEATURE BEARING.BOTTOM PLANE 0 0 0 0 0 -1;\n'
                'PLACE BEARING SO (BEARING.HOLE FITS SHAFT.AXIS) AND (BEARING.BOTTOM AGAINST SHAFT.LIP);\n'
                'PRINT BEARING;\n',
                'BEARING: (10.0, 20.0, 35.0)\n',
            ),
            (
                'BODY BLOCK 1 2 3;\n'
                'MOVE BLOCK BY (4, 5, 6);\n'
                'PRINT BLOCK;\n',
                'BLOCK: (5.0, 7.0, 9.0)\n',
            ),
            (
                'EMIT "READY\\n";\n',
                'READY\n',
            ),
            (
                emit_rapt('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'BODY A 0 0 0;\nFEATURE A.P PLANE 0 0 0 0 0 1;\nBODY B 0 0 0;\nFEATURE B.P PLANE 0 0 0 0 0 1;\nPLACE B SO (B.P AGAINST A.P);\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62029a.py', k], tests, ref)
