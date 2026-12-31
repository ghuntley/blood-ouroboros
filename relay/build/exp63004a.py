import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s, esc_dollar=False):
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
        elif esc_dollar and ch == '$':
            out.append('\\x24')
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


def emit_scratchpad(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    parts.append('write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'scratchpad63004')


def emit_socialite(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '").\n')
    parts.append('write("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), 'socialite63004')


def emit_sqlmp(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_dq(ch) + '";\n')
    parts.append('WRITE "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'sqlmp63004')


def emit_stx(raw):
    left, right = raw.split(D)
    parts = ['[macro emit]\n']
    for ch in _chunk(left):
        parts.append('write stdout "' + _esc_dq(ch, esc_dollar=True) + '"\n')
    parts.append('write stdout "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('write stdout "' + _esc_dq(ch, esc_dollar=True) + '"\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'stx63004')


def emit_tbl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('HALT;\n')
    return _make_source(raw, ''.join(parts), 'tbl63004')


def emit_unbasic(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('PRINT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'unbasic63004')


wrap = {
    'scratchpad63004': emit_scratchpad,
    'socialite63004': emit_socialite,
    'sqlmp63004': emit_sqlmp,
    'stx63004': emit_stx,
    'tbl63004': emit_tbl,
    'unbasic63004': emit_unbasic,
}


def dyn(d, k=None):
    assert d.isascii()
    return _esc_dq(d, esc_dollar=(k == 'stx63004'))


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    tag = '@@EXP63004_SLOT@@'
    while tag in t:
        tag = '@' + tag + '@'
    esc_dollar = getattr(t, 'k', None) == 'stx63004'
    extra = ".replace(/\\$/g,'\\\\x24')" if esc_dollar else ''
    return (
        f"const d={json.dumps(D)};"
        f"const e=d.replace(/\\\\/g,'\\\\\\\\').replace(/\"/g,'\\\\\"').replace(/\\n/g,'\\\\n').replace(/\\r/g,'\\\\r').replace(/\\t/g,'\\\\t'){extra};"
        f"std.out.puts(({json.dumps(left)}+{json.dumps(tag)}+{json.dumps(right)}).split({json.dumps(tag)}).join(e));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    tag = '@@EXP63004_SLOT@@'
    while tag in t:
        tag = '@' + tag + '@'
    esc_dollar = getattr(t, 'k', None) == 'stx63004'
    extra = ".replace('$','\\\\x24')" if esc_dollar else ''
    return (
        f"d={D!r}\n"
        f"e=d.replace('\\\\','\\\\\\\\').replace('\"','\\\\\"').replace('\\n','\\\\n').replace('\\r','\\\\r').replace('\\t','\\\\t'){extra}\n"
        f"print(({left!r}+{tag!r}+{right!r}).replace({tag!r},e),end='')\n"
    )


SPECS = {
    'scratchpad63004': (
        'Scratchpad II',
        'IBM Research strongly-typed CAS / SPAD language (Category/with, Domain/add, Fraction, Polynomial, Matrix) / CPython WASI',
        'pldb.io/concepts/scratchpad-ii.html',
        [
            (
                ')abbrev category MYCAT MyCat\n'
                'MyCat(): Category ==\n'
                '  double: Integer -> Integer\n'
                ')abbrev domain MYDOM MyDom\n'
                'MyDom(): MyCat == add\n'
                '  Rep ==> Integer\n'
                '  double(n) == 2 * n\n'
                'output(double(21))\n',
                '42\n',
            ),
            (
                'x := poly("x")\n'
                'p := (x + 1)^3\n'
                'dp := differentiate(p, "x")\n'
                'output(p)\n'
                'output(eval(dp, "x", 2))\n',
                'x^3 + 3*x^2 + 3*x + 1\n27\n',
            ),
            (
                'm1 := matrix([[1, 2], [3, 4]])\n'
                'm2 := transpose(m1)\n'
                'output(determinant(m1 * m2))\n'
                'output((1 // 3) + (1 // 6))\n',
                '4\n1/2\n',
            ),
            (
                emit_scratchpad('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        ')abbrev category C C\nC(): Category ==\n  foo: Integer -> Integer\nD(): C == add\n  bar(x) == x\n',
    ),
    'socialite63004': (
        'socialite',
        'Stanford SociaLite Datalog with typed tables, stratified negation and recursive head aggregates / CPython WASI',
        'pldb.io/concepts/socialite.html',
        [
            (
                'Edge(int src, int dst, int w).\n'
                'Dist(int node, int d).\n'
                'Edge(1, 2, 4).\nEdge(1, 3, 10).\nEdge(2, 3, 3).\nEdge(3, 4, 2).\n'
                'Dist(1, 0).\n'
                'Dist(v, $min(d)) :- Dist(u, du), Edge(u, v, w), d = du + w.\n'
                '?- Dist(n, d).\n',
                'Dist(1, 0)\nDist(2, 4)\nDist(3, 7)\nDist(4, 9)\n',
            ),
            (
                'Node(int id).\nBlocked(int id).\n'
                'Node(1).\nNode(2).\nNode(3).\nBlocked(2).\n'
                'Active(x) :- Node(x), !Blocked(x).\n'
                '?- Active(x).\n',
                'Active(1)\nActive(3)\n',
            ),
            (
                'Score(String team, int pts).\n'
                'Score("A", 10).\nScore("A", 15).\nScore("B", 20).\n'
                'Total(t, $sum(p)) :- Score(t, p).\n'
                '?- Total(t, s).\n',
                'Total(A, 25)\nTotal(B, 20)\n',
            ),
            (
                emit_socialite('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'Edge(int a, int b).\nEdge(1, "bad").\n',
    ),
    'sqlmp63004': (
        'SQLMP',
        'Choobineh 1991 SQL for Mathematical Programming (relational tables + CREATE MODEL, MINIMIZE/MAXIMIZE, SUBJECT TO, Simplex SOLVE) / CPython WASI',
        'pldb.io/concepts/sqlmp.html',
        [
            (
                'CREATE TABLE Products (pid INT, profit INT, hours INT);\n'
                'INSERT INTO Products VALUES (1, 40, 2);\n'
                'INSERT INTO Products VALUES (2, 30, 1);\n'
                'CREATE TABLE Cap (cid INT, max_hours INT, max_units INT);\n'
                'INSERT INTO Cap VALUES (1, 80, 50);\n'
                'CREATE MODEL Prod;\n'
                'DECLARE VARIABLES (x(pid) FROM Products);\n'
                'MAXIMIZE TotalProfit AS SUM(profit * x(pid)) FROM Products;\n'
                'SUBJECT TO (\n'
                '  HoursLimit AS SUM(hours * x(pid)) <= max_hours FROM Products JOIN Cap ON cid = 1,\n'
                '  UnitsLimit AS SUM(x(pid)) <= max_units FROM Products JOIN Cap ON cid = 1\n'
                ');\n'
                'SOLVE Prod;\n'
                'PRINT OBJECTIVE;\n'
                'SELECT IDX, VAL FROM SOL_VARS ORDER BY IDX ASC;\n',
                '1800\n1 | 30\n2 | 20\n',
            ),
            (
                'CREATE TABLE Diet (fid INT, cost INT, protein INT);\n'
                'INSERT INTO Diet VALUES (1, 3, 2);\n'
                'INSERT INTO Diet VALUES (2, 5, 4);\n'
                'CREATE MODEL MinCost;\n'
                'DECLARE VARIABLES (y(fid) FROM Diet);\n'
                'MINIMIZE Cost AS SUM(cost * y(fid)) FROM Diet;\n'
                'SUBJECT TO ( ProteinReq AS SUM(protein * y(fid)) >= 12 FROM Diet );\n'
                'SOLVE MinCost;\n'
                'PRINT OBJECTIVE;\n',
                '15\n',
            ),
            (
                'CREATE TABLE Emp (id INT, dept INT, sal INT);\n'
                'INSERT INTO Emp VALUES (1, 10, 100);\n'
                'INSERT INTO Emp VALUES (2, 20, 250);\n'
                'INSERT INTO Emp VALUES (3, 10, 150);\n'
                'SELECT id, sal FROM Emp WHERE dept = 10 ORDER BY sal DESC;\n',
                '3 | 150\n1 | 100\n',
            ),
            (
                emit_sqlmp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'CREATE MODEL Empty;\nSOLVE Empty;\n',
    ),
    'stx63004': (
        'stx',
        '1999 OEAW STx BScript macro language ([macro]..end, #var := set/int, $#var interpolation, if/for/while, write) / CPython WASI',
        'pldb.io/concepts/stx.html',
        [
            (
                '[macro sum_loop]\n'
                '#s := set 0\n'
                'for #i := 1 to $#i <= 5 step #i := int $#i + 1\n'
                '  #s := int $#s + $#i\n'
                'end\n'
                'write stdout "Sum=%d" $#s /Format /Newline\n'
                'end\n',
                'Sum=15\n',
            ),
            (
                '[macro greet #who]\n'
                'if "$#who" == "STx" then\n'
                '  write stdout "OK:$#who" /Newline\n'
                'else\n'
                '  write stdout "NO" /Newline\n'
                'end\n'
                'end\n'
                'greet "STx"\n',
                'OK:STx\n',
            ),
            (
                '#k := set 3\n'
                'while $#k > 0\n'
                '  write stdout "%d" $#k /Format\n'
                '  #k := int $#k - 1\n'
                'end\n'
                'write stdout "" /Newline\n',
                '321\n',
            ),
            (
                emit_stx('a"$#b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"$#b\\c\nd\nZ',
            ),
        ],
        '[macro bad]\nem -1 ; "forced error"\nend\n',
    ),
    'tbl63004': (
        'Tbl',
        '1974 Freiburghouse Table Building Language (LET, labels, IF..THEN..ELSE {}/[], compiled action-table VM) / CPython WASI',
        'foldoc.org/Table%20Building%20Language',
        [
            (
                '/* Lexical digit/alpha filter using pure Freiburghouse TBL EBNF */\n'
                'LET CODE_OPEN = 91;\n'
                'LET CODE_CLOSE = 93;\n'
                'SET_INPUT("a1b2c");\n'
                'EMIT(CODE_OPEN);\n'
                'SCAN: IF EOF THEN { GOTO(DONE); }\n'
                'IF IS_DIGIT THEN {\n'
                '  EMIT_CHAR;\n'
                '} ELSE {\n'
                '  IF IS_ALPHA THEN { ADD(ALPHAS, 1); }\n'
                '}\n'
                'ADVANCE;\n'
                'GOTO(SCAN);\n'
                'DONE: EMIT(CODE_CLOSE);\n'
                'EMIT(10);\n'
                'PRINT_REG(ALPHAS);\n'
                'HALT;\n',
                '[12]\n3\n',
            ),
            (
                'LET LIMIT = 5;\n'
                'LET ONE = 1;\n'
                'SET(ACC, 1);\n'
                'SET(I, ONE);\n'
                'LOOP: IF LT(I, LIMIT) THEN [\n'
                '  ADD(I, ONE);\n'
                '  MUL(ACC, I);\n'
                '  GOTO(LOOP);\n'
                ']\n'
                'PRINT_REG(ACC);\n'
                'HALT;\n',
                '120\n',
            ),
            (
                'SET(ACT, 42);\n'
                'SET(DISPATCH, PRINT_REG);\n'
                '*DISPATCH(ACT);\n'
                'CALL(SUB);\n'
                'HALT;\n'
                'SUB: EMIT(79); EMIT(75); EMIT(10); RET;\n',
                '42\nOK\n',
            ),
            (
                emit_tbl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'IF IS_DIGIT THEN { HALT;\n',
    ),
    'unbasic63004': (
        'UNBASIC',
        '1981-1982 Eric S. Raymond structured BASIC preprocessor (PROCEDURE/FUNCTION, IF/ENDIF, WHILE/WEND, FOR/NEXT) / CPython WASI',
        'catb.org/~esr/resume.html',
        [
            (
                "' Factorial via recursive FUNCTION + PROCEDURE\n"
                'FUNCTION Fact(N)\n'
                '  IF N <= 1 THEN\n'
                '    Fact = 1\n'
                '  ELSE\n'
                '    Fact = N * Fact(N - 1)\n'
                '  ENDIF\n'
                'ENDFUNC\n'
                'PROCEDURE ShowFact(K)\n'
                '  PRINT "Fact("; K; ")="; Fact(K)\n'
                'ENDPROC\n'
                'CALL ShowFact(5)\n'
                'END\n',
                'Fact(5)=120\n',
            ),
            (
                'DIM A(4)\n'
                'FOR I = 1 TO 4\n'
                '  A(I) = I * I\n'
                'NEXT I\n'
                'S = 0\n'
                'J = 1\n'
                'WHILE J <= 4\n'
                '  S = S + A(J)\n'
                '  J = J + 1\n'
                'WEND\n'
                'PRINT "SumSq="; S\n'
                'END\n',
                'SumSq=30\n',
            ),
            (
                '10 W$ = "UNBASIC"\n'
                '20 PRINT MID$(W$, 3, 5); ":"; LEN(W$)\n'
                '30 END\n',
                'BASIC:7\n',
            ),
            (
                emit_unbasic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'DIM A(2)\nPRINT A(9)\nEND\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp63004a.py', k], tests, ref)
