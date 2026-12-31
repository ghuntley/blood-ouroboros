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


def emit_aardappel(raw):
    left, right = raw.split(D)
    items = [f'out("{_esc_dq(ch)}")' for ch in _chunk(left)]
    items.append(f'out("{D}")')
    items.extend(f'out("{_esc_dq(ch)}")' for ch in _chunk(right))
    code = f"rules {{ start -> seq({', '.join(items)}); }}\nspace {{ start }}\n"
    return _make_source(raw, code, 'aardappel60056')


def emit_actpp(raw):
    left, right = raw.split(D)
    parts = ['int main() {\n']
    for ch in _chunk(left):
        parts.append('  cout << "' + _esc_dq(ch) + '";\n')
    parts.append('  cout << "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('  cout << "' + _esc_dq(ch) + '";\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'actpp60056')


def _aml_parts(s):
    if not s:
        return []
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append("''" if ch == "'" else ch)
        else:
            if buf:
                parts.append("'" + ''.join(buf) + "'")
                buf = []
            parts.append(f'CHAR({o})')
    if buf:
        parts.append("'" + ''.join(buf) + "'")
    return parts


def emit_aml(raw):
    left, right = raw.split(D)
    parts = ['MAIN: SUBR();\n']
    for ch in _chunk(left):
        args = _aml_parts(ch)
        if args:
            parts.append('  TYPE(' + ', '.join(args) + ');\n')
    parts.append(f"  TYPE('{D}');\n")
    for ch in _chunk(right):
        args = _aml_parts(ch)
        if args:
            parts.append('  TYPE(' + ', '.join(args) + ');\n')
    parts.append('END;\n')
    return _make_source(raw, ''.join(parts), 'aml60056')


def _bedsocs_parts(s):
    if not s:
        return []
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append('""' if ch == '"' else ch)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append(f'CHR$({o})')
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_bedsocs(raw):
    left, right = raw.split(D)
    lines = []
    ln = 10
    for ch in _chunk(left):
        args = _bedsocs_parts(ch)
        if args:
            lines.append(f"{ln} PRINT {'; '.join(args)};\n")
            ln += 10
    lines.append(f'{ln} PRINT "{D}";\n')
    ln += 10
    for ch in _chunk(right):
        args = _bedsocs_parts(ch)
        if args:
            lines.append(f"{ln} PRINT {'; '.join(args)};\n")
            ln += 10
    lines.append(f'{ln} END\n')
    return _make_source(raw, ''.join(lines), 'bedsocs60056')


def emit_bluespecbh(raw):
    left, right = raw.split(D)
    parts = [
        'package Emit where\n'
        'module mkEmit (Empty)\n'
        '  rules\n'
        '    when True ==> action\n'
    ]
    for ch in _chunk(left):
        parts.append('      $write ("' + _esc_dq(ch).replace('%', '%%') + '")\n')
    parts.append('      $write ("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('      $write ("' + _esc_dq(ch).replace('%', '%%') + '")\n')
    parts.append('      $finish (0)\n    end_action\nend_module\n')
    return _make_source(raw, ''.join(parts), 'bluespecbh60056')


def emit_ccpp(raw):
    left, right = raw.split(D)
    parts = ['int main() {\n']
    for ch in _chunk(left):
        parts.append('  cout << "' + _esc_dq(ch) + '";\n')
    parts.append('  cout << "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('  cout << "' + _esc_dq(ch) + '";\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'ccpp60056')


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
    'aardappel60056': emit_aardappel,
    'actpp60056': emit_actpp,
    'aml60056': emit_aml,
    'bedsocs60056': emit_bedsocs,
    'bluespecbh60056': emit_bluespecbh,
    'ccpp60056': emit_ccpp,
}

SPECS = {
    'aardappel60056': (
        'Aardappel',
        'Concurrent linear tree-space transformation with bags and guarded rewrite rules / CPython WASI',
        'pldb.io/concepts/aardappel.html',
        [
            (
                'rules {\n'
                '  fact($n, $acc) -> fact($n - 1, $acc * $n) when $n > 1;\n'
                '  fact($n, $acc) -> outln($acc) when $n <= 1;\n'
                '}\n'
                'space { fact(5, 1) }\n',
                '120\n',
            ),
            (
                'rules {\n'
                '  sum($a), sum($b) -> sum($a + $b);\n'
                '  done, sum($x) -> outln("SUM=" ++ $x);\n'
                '}\n'
                'space { sum(10), sum(20), sum(12), done }\n',
                'SUM=42\n',
            ),
            (
                'rules {\n'
                '  pair($a, $b) -> pair($b, $a) when $a > $b;\n'
                '  emit, pair($a, $b) -> outln($a ++ ":" ++ $b);\n'
                '}\n'
                'space { pair(9, 4), emit }\n',
                '4:9\n',
            ),
            (
                emit_aardappel('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'rules { loop($x) -> loop($x + 1); } space { loop(1) }\n',
            'rules { bad -> ; }\n',
        ],
    ),
    'actpp60056': (
        'ACT++',
        'Concurrent actor-based C++ with ACTOR inheritance, New, behavior sets, become and reply / CPython WASI',
        'hdl.handle.net/10919/19514',
        [
            (
                'class Cell : public ACTOR {\n'
                'private:\n'
                '  int val;\n'
                'public:\n'
                '  behavior empty { put };\n'
                '  behavior full { get };\n'
                '  Cell() { val = 0; become(empty); }\n'
                '  void put(int x) { val = x; become(full); }\n'
                '  int get() { become(empty); reply(val); }\n'
                '};\n'
                'int main() {\n'
                '  Cell* c = New Cell();\n'
                '  int first = c->get();\n'
                '  c->put(42);\n'
                '  cout << first << endl;\n'
                '  return 0;\n'
                '}\n',
                '42\n',
            ),
            (
                'class Accum : public ACTOR {\n'
                'private:\n'
                '  int total;\n'
                'public:\n'
                '  Accum(int init) { total = init; }\n'
                '  void add(int x) { total = total + x; }\n'
                '  int read() { reply(total); }\n'
                '};\n'
                'int main() {\n'
                '  Accum* a = New Accum(10);\n'
                '  a->add(5);\n'
                '  a->add(7);\n'
                '  cout << a->read() << endl;\n'
                '  return 0;\n'
                '}\n',
                '22\n',
            ),
            (
                'class Worker : public ACTOR {\n'
                'public:\n'
                '  int mul(int x, int y) { reply(x * y); }\n'
                '};\n'
                'int main() {\n'
                '  Worker* w = New Worker();\n'
                '  int p = w->mul(6, 7);\n'
                '  printf("P=%d\\n", p);\n'
                '  return 0;\n'
                '}\n',
                'P=42\n',
            ),
            (
                emit_actpp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'class One : public ACTOR {\n'
            'public:\n'
            '  behavior locked { unlock };\n'
            '  One() { become(locked); }\n'
            '  int read() { reply(1); }\n'
            '  void unlock() {}\n'
            '};\n'
            'int main() { One* o = New One(); return o->read(); }\n',
            'int broken() { return 1; }\n',
        ],
    ),
    'aml60056': (
        'AML',
        'IBM A Manufacturing Language with SUBR, geometric vectors, MOVE/DMOVE, APPLY monitors and TYPE / CPython WASI',
        'doi.org/10.1177/027836498200100302',
        [
            (
                'COMPUTE: SUBR(P, OFFSET);\n'
                '  V: NEW P + OFFSET * 2;\n'
                '  RETURN(V);\n'
                'END;\n'
                'MAIN: SUBR();\n'
                '  RES = COMPUTE(<1, 2, 3>, <0, 1, 2>);\n'
                '  PRINT(RES, RES(3));\n'
                'END;\n',
                '<1, 4, 7> 7\n',
            ),
            (
                'MAIN: SUBR();\n'
                '  FMON: NEW APPLY($, PINCH_FORCE(5));\n'
                '  MOVE(GRIPPER, 2, FMON);\n'
                '  DMOVE(GRIPPER, 4, FMON);\n'
                '  STATUS = IF QMONITOR(FMON) EQ 1 THEN \'TRIPPED\' ELSE \'CLEAR\';\n'
                '  PRINT(QPOSITION(GRIPPER), STATUS);\n'
                'END;\n',
                '6 TRIPPED\n',
            ),
            (
                'FACT: SUBR(N);\n'
                '  ACC = 1;\n'
                '  WHILE N GT 1 DO;\n'
                '    ACC = ACC * N;\n'
                '    N = N - 1;\n'
                '  END;\n'
                '  RETURN(ACC);\n'
                'END;\n'
                'PRINT(FACT(5));\n',
                '120\n',
            ),
            (
                emit_aml("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        [
            'MAIN: SUBR(); PRINT(MISSING_VAR); END;\n',
            'MAIN: SUBR(); X = <1, 2> + <1, 2, 3>; END;\n',
        ],
    ),
    'bedsocs60056': (
        'BEDSOCS',
        'Bradford Educational Simulation Language for Continuous Systems with BASIC and RK4 DER ODEs / CPython WASI',
        'pldb.io/concepts/bedsocs.html',
        [
            (
                'INITIAL\n'
                '  X = 1.0\n'
                '  K = 2.0\n'
                '  DT = 0.05\n'
                '  PRDEL = 0.5\n'
                'END\n'
                'DYNAMIC\n'
                '  DER(X) = -K * X\n'
                '  PRINT T; " "; X\n'
                'END\n'
                'TERMINATE\n'
                '  TIMVAL = 1.0\n'
                'END\n',
                '0 1\n0.5000 0.3679\n1 0.1353\n',
            ),
            (
                'INITIAL\n'
                '  A = 3\n'
                '  Y = 0\n'
                '  DT = 0.1\n'
                'END\n'
                'EQUATIONS\n'
                '  R = A * 2\n'
                '  DER(Y) = R\n'
                'END\n'
                'TERMINATE\n'
                '  TMAX = 2.0\n'
                '  PRINT "Y="; Y\n'
                'END\n',
                'Y=12\n',
            ),
            (
                '10 LET S = 0\n'
                '20 FOR I = 1 TO 5\n'
                '30 LET S = S + I * I\n'
                '40 NEXT I\n'
                '50 PRINT "SUMSQ="; S\n'
                '60 END\n',
                'SUMSQ=55\n',
            ),
            (
                emit_bedsocs('a"b\nc\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\nc\nZ',
            ),
        ],
        [
            'INITIAL\n  X = 1\nEND\nDYNAMIC\n  Y = X + 1\nEND\n',
            '10 GOTO 999\n',
        ],
    ),
    'bluespecbh60056': (
        'Bluespec BH',
        'Bluespec Classic / Bluespec Haskell with package, Reg <- mkReg, when ==> action rules / CPython WASI',
        'github.com/B-Lang-org/bsc',
        [
            (
                'package CounterTest where\n'
                'module mkCounter (Empty)\n'
                '  Reg (Bit 32) x <- mkReg 0\n'
                '  rules\n'
                '    when (x < 3) ==> action\n'
                '      let y = x + 1\n'
                '      x <= x + 1\n'
                '      $display ("x=%0d,y=%0d", x, y)\n'
                '    end_action\n'
                '    when (x >= 3) ==> action\n'
                '      $finish (0)\n'
                '    end_action\n'
                'end_module\n',
                'x=0,y=1\nx=1,y=2\nx=2,y=3\n',
            ),
            (
                'package SwapTest where\n'
                'module mkSwap (Empty)\n'
                '  Reg (Bit 32) a <- mkReg 4\n'
                '  Reg (Bit 32) b <- mkReg 9\n'
                '  rules\n'
                '    when (a < b) ==> action\n'
                '      a <= b\n'
                '      b <= a\n'
                '    end_action\n'
                '    when (a >= b) ==> action\n'
                '      $display ("%0d:%0d", a, b)\n'
                '      $finish (0)\n'
                '    end_action\n'
                'end_module\n',
                '9:4\n',
            ),
            (
                'package FibTest where\n'
                'module mkFib (Empty)\n'
                '  Reg (Bit 32) a <- mkReg 0\n'
                '  Reg (Bit 32) b <- mkReg 1\n'
                '  Reg (Bit 32) n <- mkReg 6\n'
                '  rules\n'
                '    when (n > 0) ==> action\n'
                '      a <= b\n'
                '      b <= a + b\n'
                '      n <= n - 1\n'
                '    end_action\n'
                '    when (n == 0) ==> action\n'
                '      $display ("F6=%0d", a)\n'
                '      $finish (0)\n'
                '    end_action\n'
                'end_module\n',
                'F6=8\n',
            ),
            (
                emit_bluespecbh('a"b\\c%d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c%d\nZ',
            ),
        ],
        [
            'package Dead where\n'
            'module mkDead (Empty)\n'
            '  Reg (Bit 32) x <- mkReg 0\n'
            '  rules\n'
            '    when (x > 10) ==> action\n'
            '      $finish (0)\n'
            '    end_action\n'
            'end_module\n',
            'package Bad where\n',
        ],
    ),
    'ccpp60056': (
        'CC++',
        'Compositional C++ with par, parfor, spawn, atomic monitors and single-assignment sync variables / CPython WASI',
        'en.wikipedia.org/wiki/Compositional_C%2B%2B',
        [
            (
                'void producer(sync int& s) {\n'
                '  s = 42;\n'
                '}\n'
                'void consumer(sync int& s) {\n'
                '  cout << "GOT=" << s << endl;\n'
                '}\n'
                'int main() {\n'
                '  sync int ch;\n'
                '  par {\n'
                '    consumer(ch);\n'
                '    producer(ch);\n'
                '  }\n'
                '  return 0;\n'
                '}\n',
                'GOT=42\n',
            ),
            (
                'int acc = 0;\n'
                'atomic void add_safe(int v) {\n'
                '  int cur = acc;\n'
                '  acc = cur + v;\n'
                '}\n'
                'int main() {\n'
                '  parfor (int i = 1; i <= 5; i++) {\n'
                '    add_safe(i * i);\n'
                '  }\n'
                '  cout << acc << endl;\n'
                '  return 0;\n'
                '}\n',
                '55\n',
            ),
            (
                'void worker(sync int& out, int a, int b) {\n'
                '  out = a * b;\n'
                '}\n'
                'int main() {\n'
                '  sync int r;\n'
                '  spawn worker(r, 6, 7);\n'
                '  printf("%d\\n", r);\n'
                '  return 0;\n'
                '}\n',
                '42\n',
            ),
            (
                emit_ccpp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'int main() {\n'
            '  sync int x;\n'
            '  int y = x;\n'
            '  return y;\n'
            '}\n',
            'int main() {\n'
            '  sync int x = 1;\n'
            '  x = 2;\n'
            '  return 0;\n'
            '}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60056a.py', k], tests, ref)
