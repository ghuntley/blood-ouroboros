import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(code, raw):
    assert raw.isascii() and raw.count(D) == 1
    out = Source(code)
    out.raw = raw
    assert out.isascii() and out.count(D) == 1
    return out


def _sq_runs(s):
    out = []
    run = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != "'":
            run.append(ch)
        else:
            if run:
                out.append((True, ''.join(run)))
                run = []
            out.append((False, o))
    if run:
        out.append((True, ''.join(run)))
    return out


def _dq_escape(s):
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
        elif ch == '\0':
            out.append('\\0')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)


def emit_plzsys(raw):
    left, right = raw.split(D)
    items = []
    for is_run, v in _sq_runs(left):
        items.append("'" + v + "'" if is_run else f'CHR({v})')
    items.append("'" + D + "'")
    for is_run, v in _sq_runs(right):
        items.append("'" + v + "'" if is_run else f'CHR({v})')
    stmts = []
    for i in range(0, len(items), 32):
        stmts.append('    WRITE(' + ', '.join(items[i:i + 32]) + ')')
    code = 'EMIT MODULE\nINTERNAL\n  MAIN PROCEDURE\n' + '\n'.join(stmts) + '\n  END MAIN\nEND EMIT\n'
    return _make_source(code, raw)


def emit_loglo(raw):
    left, right = raw.split(D)
    cells = []
    if left:
        cells.append('"' + _dq_escape(left) + '" emit')
    cells.append('"' + D + '" emit')
    if right:
        cells.append('"' + _dq_escape(right) + '" emit')
    return _make_source(' | '.join(cells) + '\n', raw)


def emit_nomad(raw):
    left, right = raw.split(D)
    items = []
    for is_run, v in _sq_runs(left):
        items.append("'" + v + "'" if is_run else f'CHR({v})')
    items.append("'" + D + "'")
    for is_run, v in _sq_runs(right):
        items.append("'" + v + "'" if is_run else f'CHR({v})')
    stmts = []
    for i in range(0, len(items), 32):
        stmts.append('PRINT ' + ', '.join(items[i:i + 32]) + ';')
    return _make_source('\n'.join(stmts) + '\n', raw)


def emit_opencpp(raw):
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('std::cout << "' + _dq_escape(left) + '";')
    stmts.append('std::cout << "' + D + '";')
    if right:
        stmts.append('std::cout << "' + _dq_escape(right) + '";')
    code = 'int main() {\n  ' + '\n  '.join(stmts) + '\n  return 0;\n}\n'
    return _make_source(code, raw)


def emit_panon1(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('"' + _dq_escape(left) + '"')
    parts.append('"' + D + '"')
    if right:
        parts.append('"' + _dq_escape(right) + '"')
    code = 'INPUT ""\n"" ->. ' + ' '.join(parts) + '\n'
    return _make_source(code, raw)


def emit_pilib(raw):
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('print("' + _dq_escape(left) + '")')
    stmts.append('print("' + D + '")')
    if right:
        stmts.append('print("' + _dq_escape(right) + '")')
    return _make_source('\n'.join(stmts) + '\n', raw)


def emit_rtcpp(raw):
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('std::cout << "' + _dq_escape(left) + '";')
    stmts.append('std::cout << "' + D + '";')
    if right:
        stmts.append('std::cout << "' + _dq_escape(right) + '";')
    code = 'int main() {\n  ' + '\n  '.join(stmts) + '\n  return 0;\n}\n'
    return _make_source(code, raw)


def _unused_tag(s):
    i = 0
    while f'@@T{i}@@' in s:
        i += 1
    return f'@@T{i}@@'


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({json.dumps(body)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {
    'plzsys62027': emit_plzsys,
    'loglo62027': emit_loglo,
    'nomad62027': emit_nomad,
    'opencpp62027': emit_opencpp,
    'panon162027': emit_panon1,
    'pilib62027': emit_pilib,
    'rtcpp62027': emit_rtcpp,
}

labels = {
    'plzsys62027': ['PLZ/SYS', 'Zilog Z80/Z8000 systems language / CPython WASI'],
    'loglo62027': ['loglo', '2D spreadsheet and concatenative stack language / CPython WASI'],
    'nomad62027': ['Nomad software', 'NCSS 4GL relational database and reporting language / CPython WASI'],
    'opencpp62027': ['OpenC++', 'Shigeru Chiba C++ Metaobject Protocol extension / CPython WASI'],
    'panon162027': ['PANON-1', 'Caracciolo di Forino generalized Markov algorithm language / CPython WASI'],
    'pilib62027': ['PiLib', 'Cremet & Odersky Scala pi-calculus DSL / CPython WASI'],
    'rtcpp62027': ['RTC++', 'Ishikawa/Tokuda/Mercer real-time active-object C++ / CPython WASI'],
}

tests = {
    'plzsys62027': [
        (
            "DEMO MODULE\n"
            "INTERNAL\n"
            "  CNT BYTE := 0\n"
            "  SUM WORD := 0\n"
            "  MAIN PROCEDURE\n"
            "    DO\n"
            "      CNT := CNT + 1\n"
            "      IF CNT = 3 THEN REPEAT FI\n"
            "      SUM := SUM + CNT\n"
            "      IF CNT >= 5 THEN EXIT FI\n"
            "    OD\n"
            "    WRITE('SUM=', SUM)\n"
            "  END MAIN\n"
            "END DEMO",
            'SUM=12',
        ),
        (
            "FACTMOD MODULE\n"
            "INTERNAL\n"
            "  FACT PROCEDURE(N WORD) RETURNS (R WORD)\n"
            "    IF N <= 1 THEN RETURN 1 FI\n"
            "    RETURN N * FACT(N - 1)\n"
            "  END FACT\n"
            "  MAIN PROCEDURE\n"
            "    WRITE('5!=', FACT(5))\n"
            "  END MAIN\n"
            "END FACTMOD",
            '5!=120',
        ),
        (
            "ARRMOD MODULE\n"
            "INTERNAL\n"
            "  A ARRAY [3] BYTE := [65, 66, 67]\n"
            "  MAIN PROCEDURE\n"
            "    PUTC(A[0])\n"
            "    PUTC(A[2])\n"
            "  END MAIN\n"
            "END ARRMOD",
            'AC',
        ),
    ],
    'loglo62027': [
        (
            '6 | 7 * | emit\n'
            '10 | ^ + | ":" swap cat | emit',
            '42:52',
        ),
        (
            '"AB" | dup | cat | emit\n'
            'a1 | "!" cat | emit',
            'ABABAB!',
        ),
        (
            '3 | dup * | 16 + | emit\n'
            '100 | c1 - | 10 mod | emit',
            '255',
        ),
    ],
    'nomad62027': [
        (
            "MASTER emp(id, dept, sal);\n"
            "INSERT emp VALUES(2, 'ENG', 70);\n"
            "INSERT emp VALUES(1, 'ENG', 60);\n"
            "INSERT emp VALUES(3, 'OPS', 90);\n"
            "LIST id, sal BY id WHERE dept AMONG ('ENG');",
            '1 60\n2 70\n',
        ),
        (
            "MASTER item(k, v);\n"
            "INSERT item VALUES('B', 20);\n"
            "INSERT item VALUES('A', 42);\n"
            "LIST k, v WHERE v GT 30;",
            'A 42\n',
        ),
        (
            "LET x = 6 * 7;\n"
            "IF x EQ 42 THEN PRINT 'OK:', x ELSE PRINT 'NO';",
            'OK:42',
        ),
    ],
    'opencpp62027': [
        (
            'metaclass AutoMeta : Class {\n'
            '  void TranslateClass(ClassMeta m) {\n'
            '    m.AddGetter("val");\n'
            '    m.WrapWithTag("tag", "MOP:");\n'
            '  }\n'
            '};\n'
            'metaclass AutoMeta Box;\n'
            'class Box {\n'
            'public:\n'
            '  int val;\n'
            '  Box(int v) { val = v; }\n'
            '  String tag() { return "Box"; }\n'
            '};\n'
            'int main() {\n'
            '  Box b = new Box(42);\n'
            '  std::cout << b.tag() << "=" << b.get_val();\n'
            '  return 0;\n'
            '}',
            'MOP:Box=42',
        ),
        (
            'metaclass CountMeta : Class {\n'
            '  void TranslateClass(ClassMeta m) { }\n'
            '};\n'
            'metaclass CountMeta Pair;\n'
            'class Pair {\n'
            'public:\n'
            '  int a, b;\n'
            '  Pair(int x, int y) { a = x; b = y; }\n'
            '  int sum() { return a + b; }\n'
            '};\n'
            'int main() {\n'
            '  Pair p = new Pair(19, 23);\n'
            '  std::cout << p.sum();\n'
            '  return 0;\n'
            '}',
            '42',
        ),
        (
            'int fib(int n) {\n'
            '  if (n <= 1) return n;\n'
            '  return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'int main() {\n'
            '  std::cout << "F8=" << fib(8) << std::endl;\n'
            '  return 0;\n'
            '}',
            'F8=21\n',
        ),
    ],
    'panon162027': [
        (
            '; Unary addition via Markov rules: ||+||| -> |||||\n'
            'INPUT "||+|||"\n'
            '"+" -> ""\n',
            '|||||',
        ),
        (
            '; Binary incrementer via labeled Markov rules\n'
            'INPUT "1011#"\n'
            '"1#" -> "#0"\n'
            '"0#" ->. "1"\n'
            '"#" ->. "1"\n',
            '1100',
        ),
        (
            '; Reverse two-symbol marker and terminate\n'
            'INPUT "ABAB"\n'
            '"AB" -> "x"\n'
            '"xx" ->. "OK"\n',
            'OK',
        ),
    ],
    'pilib62027': [
        (
            'val a = new Chan[Int]()\n'
            'val b = new Chan[String]()\n'
            'spawn {\n'
            '  choice(\n'
            '    a * { x => println("A=", x) },\n'
            '    b * { s => println("B=", s) }\n'
            '  )\n'
            '}\n'
            'b("OK") * {}\n',
            'B=OK\n',
        ),
        (
            'val c = new Chan[Int]()\n'
            'def sender(ch: Chan[Int], n: Int): Unit = {\n'
            '  if (n > 0) {\n'
            '    ch(n) * { sender(ch, n - 1) }\n'
            '  }\n'
            '}\n'
            'spawn { sender(c, 3) }\n'
            'print(c? + c? + c?)\n',
            '6',
        ),
        (
            'val p = new Chan[Int]()\n'
            'val q = new Chan[Int]()\n'
            'spawn { p ! 20; q ! 22 }\n'
            'print((p?) + (q?))\n',
            '42',
        ),
    ],
    'rtcpp62027': [
        (
            'int main() {\n'
            '  within(10) {\n'
            '    work(5);\n'
            '    std::cout << "OK@5;";\n'
            '  } except {\n'
            '    std::cout << "MISS;";\n'
            '  }\n'
            '  within(3) {\n'
            '    work(8);\n'
            '    std::cout << "BAD";\n'
            '  } except {\n'
            '    std::cout << "MISS@" << rt_clock;\n'
            '  }\n'
            '  return 0;\n'
            '}',
            'OK@5;MISS@13',
        ),
        (
            'active class Sensor {\n'
            'public:\n'
            '  int id;\n'
            '  Sensor(int i) { id = i; }\n'
            '  activity() {\n'
            '    every(4, 3) {\n'
            '      std::cout << "S" << id << "@" << rt_clock << ";";\n'
            '    }\n'
            '  }\n'
            '};\n'
            'int main() {\n'
            '  Sensor s = new Sensor(1);\n'
            '  return 0;\n'
            '}',
            'S1@0;S1@4;S1@8;',
        ),
        (
            'int main() {\n'
            '  int sum = 0;\n'
            '  for (int i = 1; i <= 6; i++) sum = sum + i;\n'
            '  std::cout << "SUM=" << sum;\n'
            '  return 0;\n'
            '}',
            'SUM=21',
        ),
    ],
}

bad = {
    'plzsys62027': [
        "M MODULE\nINTERNAL\n  MAIN PROCEDURE\n    WRITE(1 / 0)\n  END MAIN\nEND M",
        "M MODULE\nINTERNAL\n  MAIN PROCEDURE\n    X := 5\n  END MAIN\nEND M",
        "M MODULE\nINTERNAL\n  MAIN PROCEDURE\n    WRITE('unclosed'",
    ],
    'loglo62027': [
        '1 0 / | emit',
        'b1 | a1',
        'drop',
    ],
    'nomad62027': [
        'LIST id FROM missing_tbl;',
        'PRINT 1 / 0;',
        'MASTER t (a, b',
    ],
    'opencpp62027': [
        'int main() { return 1 / 0; }',
        'metaclass MissingMeta A; class A {}; int main() { return 0; }',
        'int main() {',
    ],
    'panon162027': [
        'INPUT "A"\n"A" -> "AA"\n',
        'INPUT "A"',
        'INPUT "unterminated',
    ],
    'pilib62027': [
        'val c = new Chan[Int]()\nprint(c?)',
        'print(1 / 0)',
        'val x = unknownVar',
    ],
    'rtcpp62027': [
        'int main() { within(2) { work(5); } return 0; }',
        'int main() { work(-1); return 0; }',
        'int main() { int x = unknown; return 0; }',
    ],
}

refs = {
    'plzsys62027': 'rosettacode.org/wiki/Category:PLZ/SYS',
    'loglo62027': 'loglo.app/',
    'nomad62027': 'en.wikipedia.org/wiki/Nomad_software',
    'opencpp62027': 'rosettacode.org/wiki/Category:OpenC%2B%2B',
    'panon162027': 'pldb.io/concepts/panon-1.html',
    'pilib62027': 'pldb.io/concepts/pilib.html',
    'rtcpp62027': 'dl.acm.org/doi/10.1145/97946.97980',
}


def register(reg):
    for k in wrap:
        ts = tests[k]
        assert len(ts) >= 3 and all(len(set(s)) >= 2 for s in zip(*ts)), k
        reg(k, 'python', ['-B', '/tools/exp62027a.py', k], ts, refs[k])
