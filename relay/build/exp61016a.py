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


def emit_compact(raw):
    left, right = raw.split(D)
    parts = ['export circuit main(): [] {\n']
    for ch in _chunk(left):
        parts.append('  log("' + _esc_dq(ch) + '");\n')
    parts.append('  log("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  log("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'compact61016')


def emit_flogic(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('?- write("' + _esc_dq(ch) + '").\n')
    parts.append('?- write("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('?- write("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), 'flogic61016')


def emit_fpgac(raw):
    left, right = raw.split(D)
    parts = ['void main(void) {\n']
    for ch in _chunk(left):
        parts.append('  fpgac_prints("' + _esc_dq(ch) + '");\n')
    parts.append('  fpgac_prints("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  fpgac_prints("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'fpgac61016')


def emit_gotran(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('      TYPE, "' + _esc_dq(ch) + '"\n')
    parts.append('      TYPE, "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('      TYPE, "' + _esc_dq(ch) + '"\n')
    parts.append('      STOP\n      END\n')
    return _make_source(raw, ''.join(parts), 'gotran61016')


def emit_hopec(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('writes "' + _esc_dq(ch) + '";\n')
    parts.append('writes "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('writes "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'hopec61016')


def emit_idnouveau(raw):
    left, right = raw.split(D)
    parts = ['Def main = {\n']
    for ch in _chunk(left):
        parts.append('  writes "' + _esc_dq(ch) + '";\n')
    parts.append('  writes "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('  writes "' + _esc_dq(ch) + '";\n')
    parts.append('  In 0\n};\n')
    return _make_source(raw, ''.join(parts), 'idnouveau61016')


def emit_ids(raw):
    left, right = raw.split(D)
    parts = ['IDENTIFICATION DIVISION.\nPROCEDURE DIVISION.\n']
    for ch in _chunk(left):
        parts.append('  DISPLAY "' + _esc_dq(ch) + '".\n')
    parts.append('  DISPLAY "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('  DISPLAY "' + _esc_dq(ch) + '".\n')
    parts.append('  STOP RUN.\n')
    return _make_source(raw, ''.join(parts), 'ids61016')


def emit_clausal(raw):
    left, right = raw.split(D)
    parts = []
    idx = 0
    for ch in _chunk(left):
        parts.append(f's{idx} = writes("{_esc_dq(ch)}").\n')
        idx += 1
    parts.append(f's{idx} = writes("{D}").\n')
    idx += 1
    for ch in _chunk(right):
        parts.append(f's{idx} = writes("{_esc_dq(ch)}").\n')
        idx += 1
    chain = ' + '.join(f's{i}' for i in range(idx))
    parts.append(f'main = {chain}.\n')
    return _make_source(raw, ''.join(parts), 'clausal61016')


def emit_emu(raw):
    left, right = raw.split(D)
    parts = ['emu! {\nfn main() {\n']
    for ch in _chunk(left):
        parts.append('  prints("' + _esc_dq(ch) + '");\n')
    parts.append('  prints("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  prints("' + _esc_dq(ch) + '");\n')
    parts.append('}\n}\n')
    return _make_source(raw, ''.join(parts), 'emu61016')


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
    'compact61016': emit_compact,
    'flogic61016': emit_flogic,
    'fpgac61016': emit_fpgac,
    'gotran61016': emit_gotran,
    'hopec61016': emit_hopec,
    'idnouveau61016': emit_idnouveau,
    'ids61016': emit_ids,
    'clausal61016': emit_clausal,
    'emu61016': emit_emu,
}

SPECS = {
    'compact61016': (
        'Compact',
        'Midnight Network ZK smart contract language with export ledger, witness, circuit, disclose and assert / CPython WASI',
        'https://docs.midnight.network/develop/reference/compact',
        [
            (
                'pragma language_version >= 0.22;\n'
                'import CompactStandardLibrary;\n'
                'export ledger counter: Uint<32> = 10;\n'
                'witness secret_step(): Uint<32> { return 5; }\n'
                'export circuit bump(delta: Uint<32>): Uint<32> {\n'
                '  const s = secret_step();\n'
                '  assert(delta > 0, "positive");\n'
                '  counter += disclose(delta + s);\n'
                '  return counter;\n'
                '}\n'
                '// @call bump(7)\n',
                '22\n',
            ),
            (
                'export ledger valid_hash: Bytes<32> = "35af25f5a5fdac64";\n'
                'witness get_secret(): Bytes<32> { return "midnight"; }\n'
                'export circuit verify_secret(): Uint<8> {\n'
                '  const sec = get_secret();\n'
                '  const h = persistentHash<Bytes<32>>(sec);\n'
                '  assert(disclose(h == valid_hash), "hash mismatch");\n'
                '  logln("VERIFIED:", disclose(h));\n'
                '  return 1;\n'
                '}\n',
                'VERIFIED:35af25f5a5fdac64\n',
            ),
            (
                'export circuit sum_range(): Uint<32> {\n'
                '  let total: Uint<32> = 0;\n'
                '  for (const i of 1..6) {\n'
                '    total += i;\n'
                '  }\n'
                '  logln("SUM=", total);\n'
                '  return total;\n'
                '}\n',
                'SUM=15\n',
            ),
            (
                emit_compact('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'export circuit fail(): [] { assert(1 == 2, "bad proof"); }\n',
    ),
    'flogic61016': (
        'F-Logic',
        'Frame Logic deductive OO database with -> / ->> molecules, : / :: inheritance and fixpoint :- rules / CPython WASI',
        'https://en.wikipedia.org/wiki/F-logic',
        [
            (
                'john[age -> 25].\n'
                'john[hobbies ->> {tennis, chess}].\n'
                'sarah[age -> 30].\n'
                'sarah[hobbies ->> {chess, painting}].\n'
                '?P[companions ->> john] :- john[hobbies ->> ?H], ?P[hobbies ->> ?H], ?P \\= john.\n'
                '?- ?X[companions ->> john], writeln("COMPANION=", ?X).\n',
                'COMPANION=sarah\n',
            ),
            (
                'manager :: employee.\n'
                'alice : manager.\n'
                'alice[salary -> 90].\n'
                '?E : senior :- ?E : employee, ?E[salary -> ?S], ?S >= 80.\n'
                '?- ?Who : senior, writeln("SENIOR=", ?Who).\n',
                'SENIOR=alice\n',
            ),
            (
                'node1[next -> node2].\n'
                'node2[next -> node3].\n'
                '?A[reach ->> {?B}] :- ?A[next -> ?B].\n'
                '?A[reach ->> {?C}] :- ?A[next -> ?B], ?B[reach ->> {?C}].\n'
                '?- node1[reach ->> {?T}], writeln(?T).\n',
                'node2\nnode3\n',
            ),
            (
                emit_flogic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'p[x -> 1].\np[x -> 2].\n?- p[x -> ?V].\n',
    ),
    'fpgac61016': (
        'FpgaC',
        'C-to-FPGA high-level synthesis subset with bit-width types int:N, registers, bitwise ops and printf / CPython WASI',
        'https://pldb.io/concepts/fpgac.html',
        [
            (
                'int:4 reg_cnt = 14;\n'
                'void main(void) {\n'
                '  int:4 x = reg_cnt + 3;\n'
                '  printf("WRAP=%d\\n", x);\n'
                '}\n',
                'WRAP=1\n',
            ),
            (
                'int:8 parity(int:8 v) {\n'
                '  int:8 p = 0;\n'
                '  while (v != 0) {\n'
                '    p = p ^ (v & 1);\n'
                '    v = v >> 1;\n'
                '  }\n'
                '  return p;\n'
                '}\n'
                'void main(void) {\n'
                '  printf("P=%d:%d\\n", parity(11), parity(15));\n'
                '}\n',
                'P=1:0\n',
            ),
            (
                'void main(void) {\n'
                '  int acc = 0;\n'
                '  int i = 0;\n'
                '  for (i = 1; i <= 5; i++) {\n'
                '    acc += i * 2;\n'
                '  }\n'
                '  printf("ACC=%d\\n", acc);\n'
                '}\n',
                'ACC=30\n',
            ),
            (
                emit_fpgac('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'void main(void) { undeclared = 5; }\n',
    ),
    'gotran61016': (
        'GOTRAN',
        'IBM 1620 load-and-go FORTRAN subset with DO loops, arithmetic IF (e) n1,n2,n3, I..N integers and PRINT/PUNCH / CPython WASI',
        'https://en.wikipedia.org/wiki/IBM_1620#GOTRAN',
        [
            (
                'C SUM 1 TO 5\n'
                '      ISUM = 0\n'
                '      DO 10 I = 1, 5\n'
                '   10 ISUM = ISUM + I\n'
                '      PRINT, ISUM\n'
                '      STOP\n'
                '      END\n',
                '15\n',
            ),
            (
                '      N = 4\n'
                '      NFACT = 1\n'
                '   10 IF (N - 1) 30, 30, 20\n'
                '   20 NFACT = NFACT * N\n'
                '      N = N - 1\n'
                '      GO TO 10\n'
                '   30 PUNCH, NFACT\n'
                '      STOP\n'
                '      END\n',
                '24\n',
            ),
            (
                '      X = 3.0\n'
                '      Y = X ** 2 + 1.0\n'
                '      PRINT, Y\n'
                '      END\n',
                '10.0\n',
            ),
            (
                emit_gotran('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '      GO TO 999\n      END\n',
    ),
    'hopec61016': (
        'Hope+C',
        'Imperial College functional language with dec/--- pattern equations, lists (::/nil), callcc continuations and writes / CPython WASI',
        'https://en.wikipedia.org/wiki/Hope_(programming_language)',
        [
            (
                'dec fact : num -> num;\n'
                '--- fact 0 <= 1;\n'
                '--- fact n <= n * fact (n - 1);\n'
                'writeln (fact 6);\n',
                '720\n',
            ),
            (
                'dec len : list alpha -> num;\n'
                '--- len nil <= 0;\n'
                '--- len (x :: xs) <= 1 + len xs;\n'
                'dec max2 : num # num -> num;\n'
                '--- max2 (x, y) <= x if x >= y;\n'
                '--- max2 (x, y) <= y if x < y;\n'
                'writeln (len [10, 20, 30], max2 (7, 19));\n',
                '(3, 19)\n',
            ),
            (
                'writeln (callcc (lambda k => 10 + k 42));\n',
                '42\n',
            ),
            (
                emit_hopec('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'dec f : num -> num;\n--- f 1 <= 10;\nwriteln (f 2);\n',
    ),
    'idnouveau61016': (
        'Id Nouveau',
        'MIT Arvind & Nikhil non-strict dataflow language with write-once I-structure arrays, bounds and For/Next loops / CPython WASI',
        'https://en.wikipedia.org/wiki/Id_(programming_language)',
        [
            (
                'Def inner_product A B n = {\n'
                '  s = 0;\n'
                '  { For j From 1 To n Do\n'
                '      Next s = s + A[j] * B[j]\n'
                '  };\n'
                '  In s\n'
                '};\n'
                'Def main = {\n'
                '  A = array(1, 3);\n'
                '  B = array(1, 3);\n'
                '  A[1] = 2; A[2] = 3; A[3] = 4;\n'
                '  B[1] = 5; B[2] = 6; B[3] = 7;\n'
                '  writeln (inner_product A B 3)\n'
                '  In 0\n'
                '};\n',
                '56\n',
            ),
            (
                '% Non-strict out-of-order I-structure read before write!\n'
                'Def main = {\n'
                '  Y = array(1, 2);\n'
                '  x = Y[2] + 5;\n'
                '  Y[2] = Y[1] * 10;\n'
                '  Y[1] = 3;\n'
                '  writeln x\n'
                '  In 0\n'
                '};\n',
                '35\n',
            ),
            (
                'Def map_sq X = {\n'
                '  l, u = bounds X;\n'
                '  Y = array(l, u);\n'
                '  { For j From l To u Do\n'
                '      Y[j] = X[j] * X[j]\n'
                '  };\n'
                '  In Y\n'
                '};\n'
                'Def main = {\n'
                '  A = array(1, 3);\n'
                '  A[1] = 2; A[2] = 4; A[3] = 6;\n'
                '  B = map_sq A;\n'
                '  writeln B[3]\n'
                '  In 0\n'
                '};\n',
                '36\n',
            ),
            (
                emit_idnouveau('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'Def main = { Y = array(1, 2); Y[1] = 10; Y[1] = 20; In 0 };\n',
    ),
    'ids61016': (
        'Integrated Data Store',
        "Charles Bachman's 1964 GE IDS network database DML (RECORD, SET, STORE, RETRIEVE FIRST/NEXT/HEAD, MODIFY, DELETE) / CPython WASI",
        'https://pldb.io/concepts/ids.html',
        [
            (
                'SCHEMA BANK.\n'
                'RECORD DEPT FIELDS DNAME.\n'
                'RECORD EMP FIELDS ENAME, SAL.\n'
                'SET DEPT-EMP OWNER DEPT MEMBER EMP.\n'
                'PROCEDURE DIVISION.\n'
                '  MOVE "ENG" TO DNAME.\n'
                '  STORE DEPT.\n'
                '  MOVE "ALICE" TO ENAME.\n'
                '  MOVE 100 TO SAL.\n'
                '  STORE EMP.\n'
                '  MOVE "BOB" TO ENAME.\n'
                '  MOVE 120 TO SAL.\n'
                '  STORE EMP.\n'
                '  RETRIEVE FIRST EMP WITHIN DEPT-EMP.\n'
                '  DISPLAYLN ENAME ":" SAL.\n'
                '  RETRIEVE NEXT EMP WITHIN DEPT-EMP.\n'
                '  DISPLAYLN ENAME ":" SAL.\n'
                '  STOP RUN.\n',
                'ALICE:100\nBOB:120\n',
            ),
            (
                'RECORD ITEM FIELDS CODE, QTY.\n'
                'PROCEDURE DIVISION.\n'
                '  MOVE "A1" TO CODE.\n'
                '  MOVE 5 TO QTY.\n'
                '  STORE ITEM.\n'
                '  MOVE 9 TO QTY.\n'
                '  MODIFY ITEM.\n'
                '  RETRIEVE ITEM WHERE CODE = "A1".\n'
                '  DISPLAYLN CODE "=" QTY.\n'
                '  STOP RUN.\n',
                'A1=9\n',
            ),
            (
                'RECORD ORG FIELDS ONAME.\n'
                'RECORD PROJ FIELDS PNAME.\n'
                'SET ORG-PROJ OWNER ORG MEMBER PROJ.\n'
                'PROCEDURE DIVISION.\n'
                '  MOVE "MIT" TO ONAME.\n'
                '  STORE ORG.\n'
                '  MOVE "MAC" TO PNAME.\n'
                '  STORE PROJ.\n'
                '  RETRIEVE HEAD ORG WITHIN ORG-PROJ.\n'
                '  DISPLAYLN "OWNER=" ONAME.\n'
                '  STOP RUN.\n',
                'OWNER=MIT\n',
            ),
            (
                emit_ids('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'RECORD R FIELDS X.\nPROCEDURE DIVISION.\n  RETRIEVE R WHERE X = 999.\n  STOP RUN.\n',
    ),
    'clausal61016': (
        'Clausal Language',
        'Voda & Komara FMFI Bratislava clausal recursive language over natural numbers (0, x+1) and pairs (x,y) / CPython WASI',
        'https://pldb.io/concepts/clausal-lang.html',
        [
            (
                'sum_n(0) = 0.\n'
                'sum_n(x+1) = sum_n(x) + (x + 1).\n'
                'main = writeln(sum_n(10)).\n',
                '55\n',
            ),
            (
                'swap((x, y)) = (y, x).\n'
                'pair_sum((x, y)) = x + y.\n'
                'main = writeln(swap((3, 7)), ":", pair_sum((3, 7))).\n',
                '(7, 3):10\n',
            ),
            (
                'even(0).\n'
                'even(x+1) <- !even(x).\n'
                'main = writeln(even(6), ",", even(5)).\n',
                'true,false\n',
            ),
            (
                emit_clausal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'f(0) = 1.\nmain = writeln(f(2)).\n',
    ),
    'emu61016': (
        'emu',
        'Caleb Win GPGPU compute DSL (emu! { fn ... }) with global buffers, get_global_id and SIMD launch / CPython WASI',
        'https://pldb.io/concepts/emu.html',
        [
            (
                'emu! {\n'
                '  fn vec_add(global a: [i32], global b: [i32], global out: [i32]) {\n'
                '    let i = get_global_id(0);\n'
                '    out[i] = a[i] + b[i];\n'
                '  }\n'
                '  fn main() {\n'
                '    let a = [1, 2, 3, 4];\n'
                '    let b = [10, 20, 30, 40];\n'
                '    let out = [0, 0, 0, 0];\n'
                '    launch(vec_add, 4, a, b, out);\n'
                '    println(out);\n'
                '  }\n'
                '}\n',
                '[11, 22, 33, 44]\n',
            ),
            (
                'emu! {\n'
                '  fn scale(global buf: [i32], k: i32) {\n'
                '    let idx = get_global_id(0);\n'
                '    buf[idx] = buf[idx] * k;\n'
                '  }\n'
                '  fn main() {\n'
                '    let d = [2, 5, 9];\n'
                '    launch(scale, 3, d, 3);\n'
                '    println(d[0], ":", d[1], ":", d[2]);\n'
                '  }\n'
                '}\n',
                '6:15:27\n',
            ),
            (
                'emu! {\n'
                '  fn main() {\n'
                '    let s = 0;\n'
                '    for i in 1..6 {\n'
                '      s += i;\n'
                '    }\n'
                '    println("SUM=", s);\n'
                '  }\n'
                '}\n',
                'SUM=15\n',
            ),
            (
                emit_emu('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'emu! { fn main() { println(get_global_id(0)); } }\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61016a.py', k], tests, ref)
