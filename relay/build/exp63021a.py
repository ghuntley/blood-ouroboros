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


def emit_sesl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'emit: "{_esc_dq(ch)}"\n')
    parts.append(f'emit: "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'emit: "{_esc_dq(ch)}"\n')
    return _make_source(raw, ''.join(parts), 'sesl63021')


def emit_simcal(raw):
    left, right = raw.split(D)
    parts = ['PROGRAM Emit;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append(f'  WRITE("{_esc_dq(ch)}");\n')
    parts.append(f'  WRITE("{D}");\n')
    for ch in _chunk(right):
        parts.append(f'  WRITE("{_esc_dq(ch)}");\n')
    parts.append('END.\n')
    return _make_source(raw, ''.join(parts), 'simcal63021')


def emit_speedcode(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'PRNT "{_esc_dq(ch)}"\n')
    parts.append(f'PRNT "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'PRNT "{_esc_dq(ch)}"\n')
    parts.append('STOP\n')
    return _make_source(raw, ''.join(parts), 'speedcode63021')


def emit_tramp(raw):
    left, right = raw.split(D)
    parts = [f'"{_esc_dq(ch)}"' for ch in _chunk(left)]
    parts.append(f'"{D}"')
    parts.extend(f'"{_esc_dq(ch)}"' for ch in _chunk(right))
    return _make_source(raw, f"PRINT({', '.join(parts)})\n", 'tramp63021')


def emit_uberscript(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'write("{_esc_dq(ch)}")\n')
    parts.append(f'write("{D}")\n')
    for ch in _chunk(right):
        parts.append(f'write("{_esc_dq(ch)}")\n')
    return _make_source(raw, ''.join(parts), 'uberscript63021')


def emit_vectorc(raw):
    left, right = raw.split(D)
    parts = ['int main() {\n']
    for ch in _chunk(left):
        parts.append(f'  cout << "{_esc_dq(ch)}";\n')
    parts.append(f'  cout << "{D}";\n')
    for ch in _chunk(right):
        parts.append(f'  cout << "{_esc_dq(ch)}";\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'vectorc63021')


def emit_yaps(raw):
    left, right = raw.split(D)
    parts = ['(write\n']
    for ch in _chunk(left):
        parts.append(f'  "{_esc_dq(ch)}"\n')
    parts.append(f'  "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'  "{_esc_dq(ch)}"\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'yaps63021')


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
    'sesl63021': emit_sesl,
    'simcal63021': emit_simcal,
    'speedcode63021': emit_speedcode,
    'tramp63021': emit_tramp,
    'uberscript63021': emit_uberscript,
    'vectorc63021': emit_vectorc,
    'yaps63021': emit_yaps,
}

SPECS = {
    'sesl63021': (
        'SESL',
        'Simple Expert System Language deterministic YAML-style forward-chaining rule engine / CPython WASI',
        'sesl.ai',
        [
            (
                'facts:\n'
                '  income: 120000\n'
                '  credit_score: 760\n'
                'rules:\n'
                '  - name: "ApproveLoan"\n'
                '    priority: 10\n'
                '    given:\n'
                '      - income >= 50000\n'
                '      - credit_score >= 700\n'
                '    let:\n'
                '      max_loan: income * 3\n'
                '    then:\n'
                '      set_fact:\n'
                '        status: "APPROVED"\n'
                '      emit: status\n'
                '      emit: " "\n'
                '      emit: max_loan\n'
                '      emit: "\\n"\n',
                'APPROVED 360000\n',
            ),
            (
                'facts:\n'
                '  tier: "gold"\n'
                '  subtotal: 200\n'
                'rules:\n'
                '  - name: "GoldDiscount"\n'
                '    priority: 5\n'
                '    given:\n'
                '      - tier: "gold"\n'
                '    let:\n'
                '      total: subtotal - 30\n'
                '    then:\n'
                '      set_fact:\n'
                '        final: total\n'
                '  - name: "Report"\n'
                '    priority: 1\n'
                '    given:\n'
                '      - final > 0\n'
                '    then:\n'
                '      emit: final\n'
                '      emit: "\\n"\n',
                '170\n',
            ),
            (
                'facts:\n'
                '  a: 6\n'
                '  b: 7\n'
                'emit: a * b\n'
                'emit: "\\n"\n',
                '42\n',
            ),
            (
                emit_sesl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'emit: UNDEFINED_FACT\n',
            'facts:\n  broken_line\n',
        ],
    ),
    'simcal63021': (
        'SIMCAL',
        'Malloy & Soffa 1986 Simula+Pascal discrete-event simulation with PROCESS, ACTIVATE, HOLD and TIME / CPython WASI',
        'pldb.io/concepts/simcal.html',
        [
            (
                'PROGRAM SimDemo;\n'
                'VAR total: INTEGER;\n'
                'PROCESS Worker(id, step: INTEGER);\n'
                'BEGIN\n'
                '  HOLD(step);\n'
                '  total := total + id;\n'
                '  WRITELN(TIME, ":", id, ":", total);\n'
                'END;\n'
                'BEGIN\n'
                '  total := 0;\n'
                '  ACTIVATE Worker(1, 5);\n'
                '  ACTIVATE Worker(2, 3);\n'
                '  RUN;\n'
                'END.\n',
                '3:2:2\n5:1:3\n',
            ),
            (
                'PROGRAM Relay;\n'
                'PROCESS Ping(n: INTEGER);\n'
                'BEGIN\n'
                '  IF n > 0 THEN BEGIN\n'
                '    WRITELN("T=", TIME, ",N=", n);\n'
                '    ACTIVATE Ping(n - 1) DELAY 2;\n'
                '  END;\n'
                'END;\n'
                'BEGIN\n'
                '  ACTIVATE Ping(3) AT 1;\n'
                'END.\n',
                'T=1,N=3\nT=3,N=2\nT=5,N=1\n',
            ),
            (
                'PROGRAM LoopSum;\n'
                'VAR i, s: INTEGER;\n'
                'BEGIN\n'
                '  s := 0;\n'
                '  FOR i := 1 TO 6 DO s := s + i * 2;\n'
                '  WRITELN(s);\n'
                'END.\n',
                '42\n',
            ),
            (
                emit_simcal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'PROGRAM Bad;\nBEGIN\n  HOLD(5);\nEND.\n',
            'PROGRAM Bad2;\nBEGIN\n  x := 1;\nEND.\n',
        ],
    ),
    'speedcode63021': (
        'Speedcode',
        'John Backus 1953 IBM 701 3-address floating-point interpreter with ADD, SUB, MPY, SQRT, TMI, TZE, TR and PRNT / CPython WASI',
        'en.wikipedia.org/wiki/Speedcoding',
        [
            (
                'A     DATA 3\n'
                'B     DATA 4\n'
                '      MPY A, A, T1\n'
                '      MPY B, B, T2\n'
                '      ADD T1, T2, SUM\n'
                '      SQRT SUM, HYP\n'
                '      PRINT HYP\n'
                '      STOP\n',
                '5\n',
            ),
            (
                'N     DATA 5\n'
                'ONE   DATA 1\n'
                'ACC   DATA 0\n'
                'LOOP: ADD ACC, N, ACC\n'
                '      SUB N, ONE, N\n'
                '      TZE N, DONE\n'
                '      TR LOOP\n'
                'DONE: PRINT ACC\n'
                '      STOP\n',
                '15\n',
            ),
            (
                '      SET I1, 3\n'
                '      SET 100, 10\n'
                '      SET 101, 20\n'
                '      SET 102, 12\n'
                '      SET SUM, 0\n'
                'LP:   SUB I1, 1_OFF, TMP\n'
                '1_OFF DATA 1\n'
                '      ADD SUM, 99(I1), SUM\n'
                '      TIX I1, LP\n'
                '      PRINT SUM\n'
                '      STOP\n',
                '42\n',
            ),
            (
                emit_speedcode('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '      TR MISSING_ADDR\n      STOP\n',
            'X     DATA -4\n      SQRT X, Y\n      STOP\n',
        ],
    ),
    'tramp63021': (
        'TRAMP',
        'Ash & Sibley 1968 Michigan associative (R,A,V) triple memory and deductive processor with STORE, DEFINE and FIND / CPython WASI',
        'pldb.io/concepts/tramp.html',
        [
            (
                'STORE(PARENT, ALICE, BOB)\n'
                'STORE(PARENT, BOB, CAROL)\n'
                'DEFINE(GRANDPARENT, ?x, ?z, PARENT(?x, ?y), PARENT(?y, ?z))\n'
                'FIND(GRANDPARENT, ALICE, ?gc)\n',
                '(GRANDPARENT, ALICE, CAROL)\n',
            ),
            (
                'STORE(COLOR, APPLE, RED)\n'
                'STORE(COLOR, SKY, BLUE)\n'
                'STORE(COLOR, CHERRY, RED)\n'
                'FIND(COLOR, ?item, RED)\n',
                '(COLOR, APPLE, RED)\n(COLOR, CHERRY, RED)\n',
            ),
            (
                'STORE(EDGE, N1, N2)\n'
                'STORE(EDGE, N2, N3)\n'
                'DEFINE(PATH, ?a, ?b, EDGE(?a, ?b))\n'
                'DEFINE(PATH, ?a, ?c, EDGE(?a, ?b), PATH(?b, ?c))\n'
                'FIND(PATH, N1, N3)\n',
                '(PATH, N1, N3)\n',
            ),
            (
                emit_tramp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'STORE(A, B, C)\nFIND(A, B, Z)\n',
            'UNKNOWN_CMD(1)\n',
        ],
    ),
    'uberscript63021': (
        'UberScript',
        'James Strachan 2011 type-annotated CoffeeScript-style language with class, typed -> functions and runtime type checks / CPython WASI',
        'pldb.io/concepts/uberscript.html',
        [
            (
                'add = (a: Number, b: Number): Number ->\n'
                '  a + b\n'
                'x: Number = add(20, 22)\n'
                'console.log(x)\n',
                '42\n',
            ),
            (
                'class Counter\n'
                '  constructor: (start: Number) ->\n'
                '    this.val = start\n'
                '  inc: (step: Number): Number ->\n'
                '    this.val = this.val + step\n'
                '    this.val\n'
                'c = new Counter(10)\n'
                'for i in [1..3]\n'
                '  c.inc(i)\n'
                'console.log(c.val)\n',
                '16\n',
            ),
            (
                'classify = (n: Number): String ->\n'
                '  if n > 0\n'
                '    return "POS"\n'
                '  else\n'
                '    return "NONPOS"\n'
                'console.log(classify(5), classify(-1))\n',
                'POS NONPOS\n',
            ),
            (
                emit_uberscript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'f = (x: Number): Number ->\n  x + 1\nf("oops")\n',
            'x: String = 42\n',
        ],
    ),
    'vectorc63021': (
        'Vector C',
        'Li & Schwetman 1985 Purdue Cyber 205 vector C with vector arrays, slice descriptors, where-masking and @sum/@dot / CPython WASI',
        'docs.lib.purdue.edu/cstech/398',
        [
            (
                'int main() {\n'
                '  vector int a[4] = {1, 2, 3, 4};\n'
                '  vector int b[4] = {10, 20, 30, 40};\n'
                '  vector int c[4];\n'
                '  c[0:3] = a[0:3] + b[0:3];\n'
                '  printf("%d,%d\\n", @sum(c[0:3]), @dot(a[0:3], b[0:3]));\n'
                '  return 0;\n'
                '}\n',
                '110,300\n',
            ),
            (
                'int main() {\n'
                '  vector int x[4] = {-2, 3, -1, 5};\n'
                '  vector int y[4] = {0, 0, 0, 0};\n'
                '  where (x[0:3] > 0) y[0:3] = x[0:3] * 10;\n'
                '  printf("%d\\n", @sum(y[0:3]));\n'
                '  return 0;\n'
                '}\n',
                '80\n',
            ),
            (
                'int main() {\n'
                '  vector int v[3] = {2, 4, 6};\n'
                '  v[0:2] = v[0:2] * 2 + 1;\n'
                '  cout << v[0] << ":" << v[2] << endl;\n'
                '  return 0;\n'
                '}\n',
                '5:13\n',
            ),
            (
                emit_vectorc('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'int main() {\n  vector int a[2] = {1, 2};\n  vector int b[3] = {1, 2, 3};\n  a[0:1] = b[0:2];\n  return 0;\n}\n',
            'int main() {\n  vector int a[2] = {1, 2};\n  return a[5];\n}\n',
        ],
    ),
    'yaps63021': (
        'YAPS',
        'Elizabeth Allen 1983 Maryland Yet Another Production System with (p name ... test ... --> ...) rules and (run) / CPython WASI',
        'foldoc.org/YAPS',
        [
            (
                '(p reach-box\n'
                '  (location monkey -x -reach)\n'
                '  (box -box -boxsize)\n'
                '  (location -box -x)\n'
                '  (size monkey -msize)\n'
                '  test\n'
                '  (>= -reach -boxsize)\n'
                '  -->\n'
                '  (remove 1)\n'
                '  (fact reached -box (+ -msize -boxsize))\n'
                '  (writeln "REACHED=" -box ":" (+ -msize -boxsize)))\n'
                '(fact location monkey desk 10)\n'
                '(fact box crate 8)\n'
                '(fact location crate desk)\n'
                '(fact size monkey 34)\n'
                '(run)\n',
                'REACHED=crate:42\n',
            ),
            (
                '(p step-down\n'
                '  (count -n)\n'
                '  (acc -s)\n'
                '  test\n'
                '  (> -n 0)\n'
                '  -->\n'
                '  (remove 1 2)\n'
                '  (fact count (- -n 1))\n'
                '  (fact acc (+ -s -n)))\n'
                '(p show-done\n'
                '  (count 0)\n'
                '  (acc -s)\n'
                '  -->\n'
                '  (writeln "SUM=" -s))\n'
                '(fact count 5)\n'
                '(fact acc 0)\n'
                '(run)\n',
                'SUM=15\n',
            ),
            (
                '(p match-pair\n'
                '  (item -a -)\n'
                '  (item -b -)\n'
                '  test\n'
                '  (< -a -b)\n'
                '  -->\n'
                '  (writeln -a "<" -b))\n'
                '(fact item 3 x)\n'
                '(fact item 7 y)\n'
                '(run)\n',
                '3<7\n',
            ),
            (
                emit_yaps('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(p bad-rule (a -x) --> (writeln -unbound))\n(fact a 1)\n(run)\n',
            '(p missing-arrow (a 1))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp63021a.py', k], tests, ref)
