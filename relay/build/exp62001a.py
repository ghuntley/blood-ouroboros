"""Module contract for exp620 lane 01: ParAlfl, S*, MADCAP VI, NORD PL, PL-X, RATSNO, odl, Modular C."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s: str) -> str:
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


def _chunk(s: str, size: int = 65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw: str, text: str, k: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_paralfl(raw: str) -> Source:
    left, right = raw.split(D)
    calls = [f'emit("{_esc_dq(ch)}")' for ch in _chunk(left)]
    calls.append(f'emit("{D}")')
    calls.extend(f'emit("{_esc_dq(ch)}")' for ch in _chunk(right))
    return _make_source(raw, 'main == seq(\n  ' + ',\n  '.join(calls) + '\n)\n', 'paralfl62001')


def emit_sstar(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['microprocedure Emit;\nbegin\n']
    for ch in _chunk(left):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'sstar62001')


def emit_madcap(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'madcap62001')


def emit_nordpl(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['EMIT: ENTRIES;\n']
    for ch in _chunk(left):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('  WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('END EMIT;\n')
    return _make_source(raw, ''.join(parts), 'nordpl62001')


def emit_plx(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['EMIT: PROC OPTIONS(MAIN);\n']
    for ch in _chunk(left):
        parts.append('  PUT LIST("' + _esc_dq(ch) + '");\n')
    parts.append('  PUT LIST("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  PUT LIST("' + _esc_dq(ch) + '");\n')
    parts.append('END EMIT;\n')
    return _make_source(raw, ''.join(parts), 'plx62001')


def emit_ratsno(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'ratsno62001')


def emit_odl(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'odl62001')


def emit_modularc(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['#pragma CMOD module emit\nint main(void) {\n']
    for ch in _chunk(left):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'modularc62001')


def _wrap_common(t: str):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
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


def js_wrap(t: str) -> str:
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


def py_wrap(t: str) -> str:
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
    'paralfl62001': emit_paralfl,
    'sstar62001': emit_sstar,
    'madcap62001': emit_madcap,
    'nordpl62001': emit_nordpl,
    'plx62001': emit_plx,
    'ratsno62001': emit_ratsno,
    'odl62001': emit_odl,
    'modularc62001': emit_modularc,
}

SPECS = {
    'paralfl62001': (
        'ParAlfl',
        'Yale para-functional language: defining equations, $on processor mapping, $self and synch ordering / CPython WASI',
        'https://doi.org/10.1145/72551.72554',
        [
            (
                'f(x) == (x + $self) * 2\n'
                'g(y) == y + $self\n'
                'result == (f(3) $on 1) + (g(5) $on 2)\n',
                '15\n',
            ),
            (
                'step(n) == synch (ab) in a:(n + 10) + b:(n * 3)\n'
                'result == step(4)\n',
                '26\n',
            ),
            (
                'sq(x) == x * x\n'
                'main == fold(\\a, b -> a + b, 0, map(sq, range(1, 5)))\n',
                '55\n',
            ),
            (
                emit_paralfl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'result == (1 $on -1)\n',
            'result == synch (ab) in a:1 + 2\n',
        ],
    ),
    'sstar62001': (
        'S*',
        'Dasgupta 1978 microprogramming schema: registers, memory, cocycle simultaneous cycle snapshot and stcycle / CPython WASI',
        'https://doi.org/10.1016/0020-0190(74)90008-8',
        [
            (
                'microprocedure SwapAndFetch;\n'
                'var A, B, MAR, MBR: register;\n'
                '    MEM: memory[4];\n'
                'begin\n'
                '  A := 10; B := 25; MAR := 2;\n'
                '  MEM[2] := 77;\n'
                '  cocycle\n'
                '    A := B;\n'
                '    B := A;\n'
                '    MBR := MEM[MAR];\n'
                '    signal ReadDone;\n'
                '  coend;\n'
                '  writeln(A, ",", B, ",", MBR, ",", signals_count);\n'
                'end\n',
                '25,10,77,1\n',
            ),
            (
                'microprocedure LoopAcc;\n'
                'var i, acc: register;\n'
                'begin\n'
                '  stcycle\n'
                '    i := 1;\n'
                '    acc := 0;\n'
                '  stend;\n'
                '  while i <= 5 do\n'
                '  begin\n'
                '    acc := acc + i * i;\n'
                '    i := i + 1;\n'
                '  end;\n'
                '  writeln(acc);\n'
                'end\n',
                '55\n',
            ),
            (
                'microprocedure Cond;\n'
                'var x: register;\n'
                'begin\n'
                '  x := 7;\n'
                '  if x > 5 then write("HI") else write("LO");\n'
                'end\n',
                'HI',
            ),
            (
                emit_sstar('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'microprocedure Conflict;\nvar A: register;\nbegin\n  cocycle\n    A := 1;\n    A := 2;\n  coend;\nend\n',
            'microprocedure Unclosed;\nvar A: register;\nbegin\n  stcycle\n    A := 1;\nend\n',
        ],
    ),
    'madcap62001': (
        'MADCAP VI',
        'Los Alamos 1972 structured mathematical language: forall, sets, matrices and procedures / CPython WASI',
        'https://pldb.io/concepts/madcap-vi.html',
        [
            (
                'A = [[1, 2], [3, 4]]\n'
                'B = [[2, 0], [1, 3]]\n'
                'C = A * B\n'
                'print(C)\n',
                '[[4, 6], [10, 12]]\n',
            ),
            (
                'S = 1..5\n'
                'total = 0\n'
                'forall x in S do {\n'
                '  total = total + x * 2\n'
                '}\n'
                'print(total, intersect({1, 2, 3, 4}, {3, 4, 5}))\n',
                '30 {3, 4}\n',
            ),
            (
                'procedure fact(n) {\n'
                '  if n <= 1 then return 1 else return n * fact(n - 1)\n'
                '}\n'
                'print(fact(6))\n',
                '720\n',
            ),
            (
                emit_madcap('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'A = [[1, 2]] * [[1, 2]]\n',
            'forall x in S do { print(x) }\n',
        ],
    ),
    'nordpl62001': (
        'NORD PL',
        'Norsk Data SINTRAN III medium-level language: registers, DATA tables, @indexed addressing and GO labels / CPython WASI',
        'https://www.ndwiki.org/wiki/NPL',
        [
            (
                'SUMTAB: ENTRIES;\n'
                'COMMENT SUM TABLE USING INDEXED ADDRESSING;\n'
                '  REG R0, R1, R2;\n'
                '  LABEL LOOP, DONE;\n'
                '  R0 := 0;\n'
                '  R1 := TABLE;\n'
                '  R2 := 0;\n'
                'LOOP:\n'
                '  IF R0 >= 4 THEN GO DONE;\n'
                '  R2 := R2 + @R1[R0];\n'
                '  R0 := R0 + 1;\n'
                '  GO LOOP;\n'
                'DONE:\n'
                '  WRITELN(R2);\n'
                '  RETURN;\n'
                'TABLE: DATA 10, 20, 30, 40;\n'
                'END SUMTAB;\n',
                '100\n',
            ),
            (
                'MUTATE: ENTRIES;\n'
                '  REG R0, R1;\n'
                '  R0 := ARR;\n'
                '  R1 := 1;\n'
                '  @R0[R1] := 99;\n'
                '  WRITELN(@R0[0], ",", @R0[1]);\n'
                '  RETURN;\n'
                'ARR: DATA 5, 6;\n'
                'END MUTATE;\n',
                '5,99\n',
            ),
            (
                'LOOPW: ENTRIES;\n'
                '  REG R0, R1;\n'
                '  R0 := 1; R1 := 1;\n'
                '  WHILE R0 <= 5 DO\n'
                '    R1 := R1 * R0;\n'
                '    R0 := R0 + 1;\n'
                '  END;\n'
                '  WRITELN(R1);\n'
                'END LOOPW;\n',
                '120\n',
            ),
            (
                emit_nordpl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'BAD: ENTRIES;\n  REG R0;\n  GO MISSING;\nEND BAD;\n',
            'BAD2: ENTRIES;\n  REG R0;\n  WRITELN(UNDECL);\nEND BAD2;\n',
        ],
    ),
    'plx62001': (
        'PL-X',
        'IBM z/OS systems programming language: PROC, DCL structures, PTR/BASED/ADDR, DO loops and PUT LIST / CPython WASI',
        'https://pldb.io/concepts/pl-x.html',
        [
            (
                'MYPROG: PROC(N) OPTIONS(MAIN);\n'
                '  DCL 1 HDR, 2 TAG CHAR(4) INIT("OK"), 2 LEN FIXED BIN(31) INIT(10);\n'
                '  DCL P PTR;\n'
                '  DCL 1 VIEW BASED(P), 2 TAG CHAR(4), 2 LEN FIXED BIN(31);\n'
                '  P = ADDR(HDR);\n'
                '  VIEW.LEN = VIEW.LEN + 32;\n'
                '  PUT SKIP LIST(HDR.TAG || ":" || HDR.LEN);\n'
                'END MYPROG;\n',
                'OK:42\n',
            ),
            (
                'FACT: PROC(N);\n'
                '  DCL N FIXED BIN(31);\n'
                '  IF N <= 1 THEN RETURN(1);\n'
                '  RETURN(N * FACT(N - 1));\n'
                'END FACT;\n'
                'MAIN: PROC;\n'
                '  DCL I FIXED BIN(31);\n'
                '  DCL S FIXED BIN(31) INIT(0);\n'
                '  DO I = 1 TO 4;\n'
                '    S = S + FACT(I);\n'
                '  END;\n'
                '  PUT SKIP LIST(S);\n'
                'END MAIN;\n',
                '33\n',
            ),
            (
                'TEST: PROC;\n'
                '  DCL X FIXED BIN(31) INIT(3);\n'
                '  IF X = 3 THEN DO; X = X * 10; END;\n'
                '  PUT LIST(X);\n'
                'END TEST;\n',
                '30',
            ),
            (
                emit_plx('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'BAD: PROC;\n  GOTO NOWHERE;\nEND BAD;\n',
            'BAD2: PROC;\n  PUT LIST(MISSING);\nEND BAD2;\n',
        ],
    ),
    'ratsno62001': (
        'RATSNO',
        'Hanson 1977 Ratfor-structured SNOBOL4: control blocks, pattern matching (SPAN/BREAK/ARB) and & concat / CPython WASI',
        'https://pldb.io/concepts/ratsno.html',
        [
            (
                'line = "key=1234;rest"\n'
                'if (line ? BREAK("=").k "=" SPAN("0123456789").v) {\n'
                '  OUTPUT = k & ":" & v\n'
                '}\n',
                'key:1234\n',
            ),
            (
                's = "foo bar foo"\n'
                'while (s ? "foo" = "baz") {\n'
                '}\n'
                'OUTPUT = s\n',
                'baz bar baz\n',
            ),
            (
                'define fact(n) {\n'
                '  if (n <= 1) return 1\n'
                '  return n * fact(n - 1)\n'
                '}\n'
                'sum = 0\n'
                'for (i = 1; i <= 5; i = i + 1) {\n'
                '  if (i == 3) next\n'
                '  sum = sum + i\n'
                '}\n'
                'OUTPUT = sum & "," & fact(5)\n',
                '12,120\n',
            ),
            (
                emit_ratsno('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'if (1) { write(UNDEF) }\n',
            'while (1) { unclosed\n',
        ],
    ),
    'odl62001': (
        'odl',
        'ODMG Object Definition Language + OQL: interfaces, extents, inverse relationships and select-from-where / CPython WASI',
        'https://en.wikipedia.org/wiki/Object_Data_Management_Group',
        [
            (
                'class Dept (extent Depts key dname) {\n'
                '  attribute string dname;\n'
                '  relationship set<Emp> emps inverse Emp::dept;\n'
                '};\n'
                'class Emp (extent Emps key ename) {\n'
                '  attribute string ename;\n'
                '  attribute long salary;\n'
                '  relationship Dept dept inverse Dept::emps;\n'
                '};\n'
                'create Dept d1(dname = "Eng");\n'
                'create Emp e1(ename = "Ada", salary = 120);\n'
                'create Emp e2(ename = "Bob", salary = 90);\n'
                'link e1.dept = d1;\n'
                'link e2.dept = d1;\n'
                'println(count(d1.emps));\n'
                'select e.ename from e in Emps where e.salary >= 100;\n',
                '2\nAda\n',
            ),
            (
                'enum Role { ADMIN, GUEST };\n'
                'interface User (extent Users) {\n'
                '  attribute string name;\n'
                '  attribute Role role;\n'
                '};\n'
                'create User u1(name = "Eve", role = ADMIN);\n'
                'create User u2(name = "Zoe", role = GUEST);\n'
                'select u.name from u in Users where u.role == ADMIN;\n',
                'Eve\n',
            ),
            (
                'class Item (extent Items) {\n'
                '  attribute long price;\n'
                '};\n'
                'create Item i1(price = 15);\n'
                'create Item i2(price = 25);\n'
                'println(i1.price + i2.price);\n',
                '40\n',
            ),
            (
                emit_odl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'class Bad (extent Bads) {\n  relationship Missing rel;\n};\n',
            'select x.a from x in NoExtent;\n',
        ],
    ),
    'modularc62001': (
        'Modular C',
        'Gustedt INRIA Modular C: #pragma CMOD module/import/declaration/definition and composed identifiers / CPython WASI',
        'https://hal.science/hal-01183459',
        [
            (
                "#pragma CMOD module math'core\n"
                "#pragma CMOD declaration\n"
                "int square(int x);\n"
                "#pragma CMOD definition\n"
                "static int bias = 1;\n"
                "int square(int x) { return x * x + bias; }\n"
                "#pragma CMOD module app\n"
                "#pragma CMOD import math'core\n"
                "int main(void) {\n"
                "  printf(\"%d\\n\", math'core'square(6));\n"
                "  return 0;\n"
                "}\n",
                '37\n',
            ),
            (
                "#pragma CMOD separator ::\n"
                "#pragma CMOD module util::str\n"
                "void greet(void) { puts(\"ModC\"); }\n"
                "#pragma CMOD module entry\n"
                "#pragma CMOD import util::str\n"
                "int main(void) {\n"
                "  util::str::greet();\n"
                "  return 0;\n"
                "}\n",
                'ModC\n',
            ),
            (
                "int fact(int n) {\n"
                "  int r = 1;\n"
                "  for (int i = 2; i <= n; i++) { r = r * i; }\n"
                "  return r;\n"
                "}\n"
                "int main(void) {\n"
                "  printf(\"%d\\n\", fact(5));\n"
                "  return 0;\n"
                "}\n",
                '120\n',
            ),
            (
                emit_modularc('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "#pragma CMOD module A\n#pragma CMOD import B\n#pragma CMOD module B\n#pragma CMOD import A\nint main(void) { return 0; }\n",
            "#pragma CMOD module secret\nstatic int hidden(void) { return 7; }\n#pragma CMOD module mainmod\n#pragma CMOD import secret\nint main(void) { return secret'hidden(); }\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62001a.py', k], tests, ref)
