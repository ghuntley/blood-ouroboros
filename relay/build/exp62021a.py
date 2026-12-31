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


def emit_mizar(raw):
    left, right = raw.split(D)
    parts = ['environ\nbegin\n']
    for ch in _chunk(left):
        parts.append('writes("' + _esc_dq(ch) + '");\n')
    parts.append('writes("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('writes("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'mizar62021')


def emit_rpgii(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('     C                     DSPLY "' + _esc_dq(ch) + '"\n')
    parts.append('     C                     DSPLY "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('     C                     DSPLY "' + _esc_dq(ch) + '"\n')
    parts.append('     C                     SETON                     LR\n')
    return _make_source(raw, ''.join(parts), 'rpgii62021')


def emit_metaiv(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('writes("' + _esc_dq(ch) + '");\n')
    parts.append('writes("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('writes("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'metaiv62021')


def emit_mpsiii(raw):
    left, right = raw.split(D)
    parts = ['NAME          EMIT\n']
    for ch in _chunk(left):
        parts.append('TEXT "' + _esc_dq(ch) + '"\n')
    parts.append('TEXT "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('TEXT "' + _esc_dq(ch) + '"\n')
    parts.append('ENDATA\n')
    return _make_source(raw, ''.join(parts), 'mpsiii62021')


def emit_prose(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITES("' + _esc_dq(ch) + '")\n')
    parts.append('WRITES("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('WRITES("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'prose62021')


def emit_m2001(raw):
    left, right = raw.split(D)
    parts = ['MODULE Emit;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append('  WriteString("' + _esc_dq(ch) + '");\n')
    parts.append('  WriteString("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  WriteString("' + _esc_dq(ch) + '");\n')
    parts.append('END Emit.\n')
    return _make_source(raw, ''.join(parts), 'm200162021')


def emit_netscript(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('emit("' + _esc_dq(ch) + '");\n')
    parts.append('emit("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('emit("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'netscript62021')


def emit_objchill(raw):
    left, right = raw.split(D)
    parts = ['MODULE Emit;\n']
    for ch in _chunk(left):
        parts.append('  WRITESTR("' + _esc_dq(ch) + '");\n')
    parts.append('  WRITESTR("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  WRITESTR("' + _esc_dq(ch) + '");\n')
    parts.append('END Emit;\n')
    return _make_source(raw, ''.join(parts), 'objchill62021')


def _pax_emit_chunk(s):
    if not s:
        return ''
    args = []
    buf = []

    def flush():
        if buf:
            args.append("'" + ''.join(buf).replace("'", "''") + "'")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            args.append(f'chr({o})')
        else:
            buf.append(ch)
    flush()
    return '  write(' + ', '.join(args) + ');\n'


def emit_paxscript(raw):
    left, right = raw.split(D)
    parts = ['program Emit;\nbegin\n']
    for ch in _chunk(left):
        parts.append(_pax_emit_chunk(ch))
    parts.append("  write('" + D + "');\n")
    for ch in _chunk(right):
        parts.append(_pax_emit_chunk(ch))
    parts.append('end.\n')
    return _make_source(raw, ''.join(parts), 'paxscript62021')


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
    'mizar62021': emit_mizar,
    'rpgii62021': emit_rpgii,
    'metaiv62021': emit_metaiv,
    'mpsiii62021': emit_mpsiii,
    'prose62021': emit_prose,
    'm200162021': emit_m2001,
    'netscript62021': emit_netscript,
    'objchill62021': emit_objchill,
    'paxscript62021': emit_paxscript,
}

SPECS = {
    'mizar62021': (
        'Mizar',
        'Trybulec formal mathematical proof language with environ/begin, theorem, let, assume, thus and algebraic/equality checker / CPython WASI',
        'https://pldb.io/concepts/mizar.html',
        [
            (
                'environ\n'
                '  vocabularies NUMBERS, XBOOLE_0;\n'
                'begin\n'
                'theorem sym:\n'
                '  let x, y be set;\n'
                '  assume x = y;\n'
                '  thus y = x;\n',
                'PROVED sym\n',
            ),
            (
                'environ\n'
                '  vocabularies ARYTM;\n'
                'begin\n'
                'theorem alg:\n'
                '  let a, b be number;\n'
                '  thus (a + b) + (a - b) = 2 * a;\n',
                'PROVED alg\n',
            ),
            (
                'environ\n'
                'begin\n'
                'theorem trans:\n'
                '  let x, y, z be set;\n'
                '  assume x = y;\n'
                '  assume y = z;\n'
                '  thus x = z;\n',
                'PROVED trans\n',
            ),
            (
                emit_mizar('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'environ\nbegin\ntheorem bad:\n  let x, y be set;\n  thus x = y;\n',
    ),
    'rpgii62021': (
        'RPG II',
        'IBM System/3 fixed-format Report Program Generator (F/C/O specs, indicators, ADD/MULT/COMP/GOTO/TAG/EXCPT/DSPLY) / CPython WASI',
        'https://pldb.io/concepts/rpg-ii.html',
        [
            (
                '     FPRINT   O                        PRINTER\n'
                '     C                     Z-ADD1         I\n'
                '     C                     Z-ADD0         SUM\n'
                '     C           LOOP      TAG\n'
                '     C                     ADD  I         SUM\n'
                '     C                     ADD  1         I\n'
                '     C           I         COMP 5                    10\n'
                '     C  N10                GOTO LOOP\n'
                '     C                     DSPLYSUM\n'
                '     C                     SETON                     LR\n',
                '15\n',
            ),
            (
                '     C                     Z-ADD6         QTY\n'
                '     C                     Z-ADD7         PRICE\n'
                '     C           QTY       MULT PRICE     TOT\n'
                '     C           TOT       COMP 40                   20\n'
                '     C   20                SETON                     21\n'
                '     C   21                EXCPT\n'
                '     C                     SETON                     LR\n'
                '     OPRINT   E                21\n'
                '     O                                              "TOTAL="\n'
                '     O                         TOT\n',
                'TOTAL=42\n',
            ),
            (
                '     C                     Z-ADD100       A\n'
                '     C           A         SUB  35        B\n'
                '     C           B         DIV  5         C\n'
                '     C                     DSPLYC\n'
                '     C                     SETON                     LR\n',
                '13\n',
            ),
            (
                emit_rpgii('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '     C                     DSPLYMISSING\n     C                     SETON                     LR\n',
    ),
    'metaiv62021': (
        'Meta-IV',
        'Bjorner & Jones VDM Meta-IV specification language with mk_ records, cases, sets/maps/sequences and pre/post contracts / CPython WASI',
        'https://en.wikipedia.org/wiki/Vienna_Development_Method',
        [
            (
                'types\n'
                '  Point :: x: INT y: INT;\n'
                'functions\n'
                '  norm1(p) == cases p of mk_Point(a, b) -> a + b end\n'
                '    pre p.x >= 0 and p.y >= 0\n'
                '    post RESULT >= 0;\n'
                'writeln(norm1(mk_Point(3, 4)));\n',
                '7\n',
            ),
            (
                'functions\n'
                '  analyze(s, m) == let k = card(s union {3, 4}), d = dom(m) in k + card(d);\n'
                'writeln(analyze({1, 2, 3}, {1 |-> 10, 2 |-> 20}));\n',
                '6\n',
            ),
            (
                'functions\n'
                '  sumseq(xs) == if xs = [] then 0 else hd(xs) + sumseq(tl(xs));\n'
                'writeln(sumseq([2, 4, 6, 8]));\n',
                '20\n',
            ),
            (
                emit_metaiv('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'functions\n  pos(x) == x pre x > 0;\nwriteln(pos(0));\n',
    ),
    'mpsiii62021': (
        'MPS III',
        'Ketron MPS III mathematical programming LP modeling deck (NAME/ROWS/COLUMNS/RHS/BOUNDS/ENDATA) with two-phase Simplex solver / CPython WASI',
        'https://en.wikipedia.org/wiki/MPS_(format)',
        [
            (
                '* Minimize -3x - 2y subject to x+y<=4, 2x+y<=6, x,y>=0 => x=2,y=2,obj=-10\n'
                'NAME          PROD\n'
                'ROWS\n'
                ' N  COST\n'
                ' L  R1\n'
                ' L  R2\n'
                'COLUMNS\n'
                '    X         COST      -3.0   R1        1.0\n'
                '    X         R2        2.0\n'
                '    Y         COST      -2.0   R1        1.0\n'
                '    Y         R2        1.0\n'
                'RHS\n'
                '    RHS1      R1        4.0    R2        6.0\n'
                'ENDATA\n',
                'NAME=PROD OBJ=-10\nX=2\nY=2\n',
            ),
            (
                '* Equality + >= constraints (Phase I + Phase II)\n'
                'NAME          BLEND\n'
                'ROWS\n'
                ' N  OBJ\n'
                ' G  MINX\n'
                ' E  SUMXY\n'
                'COLUMNS\n'
                '    X1        OBJ       5.0    MINX      1.0\n'
                '    X1        SUMXY     1.0\n'
                '    X2        OBJ       2.0    SUMXY     1.0\n'
                'RHS\n'
                '    B         MINX      3.0    SUMXY     10.0\n'
                'ENDATA\n',
                'NAME=BLEND OBJ=29\nX1=3\nX2=7\n',
            ),
            (
                'NAME          BND\n'
                'ROWS\n'
                ' N  Z\n'
                ' L  C1\n'
                'COLUMNS\n'
                '    A         Z         -10.0  C1        1.0\n'
                '    B         Z         -3.0   C1        1.0\n'
                'RHS\n'
                '    R         C1        8.0\n'
                'BOUNDS\n'
                ' UP BND1      A         5.0\n'
                'ENDATA\n',
                'NAME=BND OBJ=-59\nA=5\nB=3\n',
            ),
            (
                emit_mpsiii('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'NAME BAD\nROWS\n N Z\n G C1\n L C2\nCOLUMNS\n X Z 1 C1 1\n X C2 1\nRHS\n R C1 10 C2 2\nENDATA\n',
    ),
    'prose62021': (
        'PROSE modeling language',
        'TRW 1974 MetaCalculus language with dual-number Automatic Differentiation, Newton SOLVE, MINIMIZE and RK4 SIMULATE / CPython WASI',
        'https://en.wikipedia.org/wiki/PROSE_modeling_language',
        [
            (
                'd = DERIVATIVE(x ** 3 + 2 * x ** 2 - 5 * x, x, 3)\n'
                'PRINT("DERIV=", d)\n',
                'DERIV=34\n',
            ),
            (
                'SOLVE x * x - 49 = 0 FOR x FROM 5\n'
                'MINIMIZE (z - 4) ** 2 + 10 FOR z FROM 0\n'
                'PRINT("ROOT=", x, " MIN=", z)\n',
                'ROOT=7 MIN=4\n',
            ),
            (
                'SIMULATE y = -y FROM 10 TO 1\n'
                'PRINT("Y1=", y)\n',
                'Y1=3.6788\n',
            ),
            (
                emit_prose('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'SOLVE x ** 2 + 1 = 0 FOR x FROM 0\n',
    ),
    'm200162021': (
        'M2001',
        'Modula-2-derived modular mathematical programming language with MODULE, PROCEDURE, FOR/WHILE/ELSIF and WriteString/WriteInt / CPython WASI',
        'https://pldb.io/concepts/m2001.html',
        [
            (
                'MODULE GcdDemo;\n'
                'PROCEDURE Gcd(a, b: INTEGER): INTEGER;\n'
                'BEGIN\n'
                '  WHILE b # 0 DO\n'
                '    IF a > b THEN a := a - b ELSE b := b - a END;\n'
                '  END;\n'
                '  RETURN a;\n'
                'END Gcd;\n'
                'BEGIN\n'
                '  WriteString("GCD=");\n'
                '  WriteInt(Gcd(84, 30));\n'
                '  WriteLn();\n'
                'END GcdDemo.\n',
                'GCD=6\n',
            ),
            (
                'MODULE Series;\n'
                'VAR i, sum: INTEGER;\n'
                'BEGIN\n'
                '  sum := 0;\n'
                '  FOR i := 1 TO 6 DO\n'
                '    sum := sum + i * i;\n'
                '  END;\n'
                '  WriteInt(sum);\n'
                '  WriteLn();\n'
                'END Series.\n',
                '91\n',
            ),
            (
                'MODULE Classify;\n'
                'PROCEDURE Sign(n: INTEGER): INTEGER;\n'
                'BEGIN\n'
                '  IF n < 0 THEN RETURN -1\n'
                '  ELSIF n = 0 THEN RETURN 0\n'
                '  ELSE RETURN 1\n'
                '  END;\n'
                'END Sign;\n'
                'BEGIN\n'
                '  WriteInt(Sign(-5));\n'
                '  WriteString(":");\n'
                '  WriteInt(Sign(9));\n'
                '  WriteLn();\n'
                'END Classify.\n',
                '-1:1\n',
            ),
            (
                emit_m2001('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'MODULE Bad;\nBEGIN\n  WriteInt(missing);\nEND WrongName.\n',
    ),
    'netscript62021': (
        'Netscript',
        'Columbia DCC Lab packet-stream dataflow language with packet headers, box/port wiring, connect and inject / CPython WASI',
        'https://pldb.io/concepts/netscript.html',
        [
            (
                'packet Frame { src, ttl, payload }\n'
                'box Filter(in rx; out tx) {\n'
                '  on rx(p) {\n'
                '    if (p.ttl > 0) {\n'
                '      p.ttl = p.ttl - 1;\n'
                '      send tx(p);\n'
                '    }\n'
                '  }\n'
                '}\n'
                'box Sink(in rx) {\n'
                '  on rx(p) {\n'
                '    emitln(p.src, ":", p.ttl, ":", p.payload);\n'
                '  }\n'
                '}\n'
                'instance f: Filter;\n'
                'instance s: Sink;\n'
                'connect f.tx -> s.rx;\n'
                'inject f.rx(Frame(10, 3, "DATA"));\n'
                'inject f.rx(Frame(11, 0, "DROP"));\n',
                '10:2:DATA\n',
            ),
            (
                'packet Msg { val }\n'
                'box Double(in i; out o) { on i(m) { m.val = m.val * 2; send o(m); } }\n'
                'box Out(in i) { on i(m) { emitln("V=", m.val); } }\n'
                'instance d1: Double;\n'
                'instance d2: Double;\n'
                'instance out: Out;\n'
                'connect d1.o -> d2.i;\n'
                'connect d2.o -> out.i;\n'
                'inject d1.i(Msg(9));\n',
                'V=36\n',
            ),
            (
                'packet Ping { id }\n'
                'box Echo(in p) { on p(x) { emitln("PONG#", x.id); } }\n'
                'instance e: Echo;\n'
                'inject e.p(Ping(7));\n',
                'PONG#7\n',
            ),
            (
                emit_netscript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'packet P { x }\ninject unknown.p(P(1));\n',
    ),
    'objchill62021': (
        'Object-CHILL',
        'ITU-T Z.200 Object-Oriented CHILL telecom language with MODULE, CLASS inheritance, SIGNAL/SEND/RECEIVE CASE and PROCESS / CPython WASI',
        'https://en.wikipedia.org/wiki/CHILL',
        [
            (
                'MODULE Telecom;\n'
                'SIGNAL ring(INT), ack(INT);\n'
                'CLASS Trunk;\n'
                '  DCL id INT := 0;\n'
                '  PROC init(v INT);\n'
                '    id := v;\n'
                '  END init;\n'
                '  PROC get_id() RETURNS (INT);\n'
                '    RETURN id;\n'
                '  END get_id;\n'
                'END Trunk;\n'
                'PROCESS Switch;\n'
                '  DCL ch INT := 0;\n'
                '  RECEIVE CASE\n'
                '    (ring(ch)): WRITESTR("RING=", ch, "\\n");\n'
                '    (ack(ch)): WRITESTR("ACK=", ch, "\\n");\n'
                '  ESAC;\n'
                'END Switch;\n'
                'DCL t Trunk := NEW Trunk(42);\n'
                'SEND ring(t.get_id());\n'
                'START Switch;\n'
                'END Telecom;\n',
                'RING=42\n',
            ),
            (
                'MODULE LoopDemo;\n'
                'DCL i INT := 0;\n'
                'DCL acc INT := 0;\n'
                'DO FOR i := 1 TO 5;\n'
                '  acc := acc + i * 3;\n'
                'OD;\n'
                'WRITELN("ACC=", acc);\n'
                'END LoopDemo;\n',
                'ACC=45\n',
            ),
            (
                'MODULE Inheritance;\n'
                'CLASS Base;\n'
                '  DCL x INT := 10;\n'
                '  PROC val() RETURNS (INT); RETURN x; END val;\n'
                'END Base;\n'
                'CLASS Child : Base;\n'
                '  PROC double_val() RETURNS (INT); RETURN val() * 2; END double_val;\n'
                'END Child;\n'
                'DCL c Child := NEW Child;\n'
                'WRITELN(c.double_val());\n'
                'END Inheritance;\n',
                '20\n',
            ),
            (
                emit_objchill('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'MODULE Bad;\nSEND undeclared_sig(1);\nEND Bad;\n',
    ),
    'paxscript62021': (
        'paxScript',
        'Alexander Baranovsky Object-Pascal-dialect embeddable scripting language with functions, loops and write/writeln / CPython WASI',
        'https://pldb.io/concepts/paxscript.html',
        [
            (
                'program FactDemo;\n'
                'function Fact(n: Integer): Integer;\n'
                'begin\n'
                '  if n <= 1 then Result := 1\n'
                '  else Result := n * Fact(n - 1);\n'
                'end;\n'
                'begin\n'
                "  writeln('FACT=', Fact(6));\n"
                'end.\n',
                'FACT=720\n',
            ),
            (
                'program SumDemo;\n'
                'var i, s: Integer;\n'
                'begin\n'
                '  s := 0;\n'
                '  for i := 1 to 10 do s := s + i;\n'
                "  writeln('SUM=', s);\n"
                'end.\n',
                'SUM=55\n',
            ),
            (
                'program WhileDemo;\n'
                'var x: Integer;\n'
                'begin\n'
                '  x := 1;\n'
                '  while x < 32 do x := x * 2;\n'
                '  writeln(x);\n'
                'end.\n',
                '32\n',
            ),
            (
                emit_paxscript("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'program Bad; begin writeln(missing_var); end.\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62021a.py', k], tests, ref)
