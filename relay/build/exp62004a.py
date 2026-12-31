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
        elif ch == '\x00':
            out.append('\\x00')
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


def emit_ladder(raw):
    left, right = raw.split(D)
    parts = ['LD TRUE\n']
    for ch in _chunk(left):
        parts.append('OUT "' + _esc_dq(ch) + '"\n')
    parts.append('OUT "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('OUT "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'ladder62004')


def emit_loopnpp(raw):
    left, right = raw.split(D)
    parts = ['class Emit {\n  initially {\n']
    for ch in _chunk(left):
        parts.append('    print("' + _esc_dq(ch) + '");\n')
    parts.append('    print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('    print("' + _esc_dq(ch) + '");\n')
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'loopnpp62004')


def emit_mql(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('PRINT("' + _esc_dq(ch) + '");\n')
    parts.append('PRINT("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('PRINT("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'mql62004')


def emit_pei(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'pei62004')


def emit_priz(raw):
    left, right = raw.split(D)
    parts = ['specification Emit { var ok: integer; }\n']
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'priz62004')


def emit_rbcsp(raw):
    left, right = raw.split(D)
    parts = ['process Emit =\n']
    ops = []
    for ch in _chunk(left):
        ops.append('  output("' + _esc_dq(ch) + '")')
    ops.append('  output("' + D + '")')
    for ch in _chunk(right):
        ops.append('  output("' + _esc_dq(ch) + '")')
    parts.append(';\n'.join(ops) + ';\nEmit\n')
    return _make_source(raw, ''.join(parts), 'rbcsp62004')


def emit_rhoscript(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('"' + _esc_dq(ch) + '" puts\n')
    parts.append('"' + D + '" puts\n')
    for ch in _chunk(right):
        parts.append('"' + _esc_dq(ch) + '" puts\n')
    return _make_source(raw, ''.join(parts), 'rhoscript62004')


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
    'ladder62004': emit_ladder,
    'loopnpp62004': emit_loopnpp,
    'mql62004': emit_mql,
    'pei62004': emit_pei,
    'priz62004': emit_priz,
    'rbcsp62004': emit_rbcsp,
    'rhoscript62004': emit_rhoscript,
}

SPECS = {
    'ladder62004': (
        'Ladder Logic',
        'PLC ASCII relay ladder rungs (NO/NC contacts, branches, TON, CTU) and IEC 61131-3 IL / CPython WASI',
        'pldb.io/concepts/ladder-logic.html',
        [
            (
                'VAR\n'
                '  Start := TRUE;\n'
                '  Stop := FALSE;\n'
                '  Fault := FALSE;\n'
                '  Motor := FALSE;\n'
                'END_VAR\n'
                'SCAN 3\n'
                '|--[ Start ]--[/Stop ]--( Motor )--|\n'
                '+--[ Motor ]--[/Fault ]--+\n'
                '|--[ Motor ]--(TON T1, 3 )--|\n'
                '|--[ T1 ]--(PRINT "READY")--|\n',
                'READY\n',
            ),
            (
                'VAR\n'
                '  SensorA := TRUE;\n'
                '  SensorB := TRUE;\n'
                '  Override := FALSE;\n'
                '  Out := FALSE;\n'
                'END_VAR\n'
                'LD SensorA\n'
                'AND SensorB\n'
                'OR Override\n'
                'ST Out\n'
                'PRINT Out\n',
                'TRUE\n',
            ),
            (
                'VAR\n'
                '  n := 4;\n'
                '  acc := 1;\n'
                'END_VAR\n'
                'loop: LD acc\n'
                'MUL n\n'
                'ST acc\n'
                'LD n\n'
                'SUB 1\n'
                'ST n\n'
                'GT 1\n'
                'JMPC loop\n'
                'PRINT acc\n',
                '24\n',
            ),
            (
                emit_ladder('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '|--[ A ]--|\n',
            'LD X\nJMP missing_label\n',
        ],
    ),
    'loopnpp62004': (
        'LOOPN++',
        'Lakos & Keen Object-Oriented Coloured Petri Nets (class, place, transition, when, action, initially) / CPython WASI',
        'pldb.io/concepts/loopnpp.html',
        [
            (
                'class Phil export id, right {\n'
                '  integer n = 5;\n'
                '  integer id;\n'
                '  integer right() = (id % n) + 1;\n'
                '}\n'
                'class System {\n'
                '  place thinking: Phil;\n'
                '  place eating: Phil;\n'
                '  place forks: integer;\n'
                '  transition eat {\n'
                '    from thinking: p;\n'
                '    from forks: f;\n'
                '    when p.id == f;\n'
                '    to eating: p;\n'
                '    action {\n'
                '      println("P" + p.id + "R" + p.right());\n'
                '    }\n'
                '  }\n'
                '  initially {\n'
                '    thinking = [ Phil(id=2) ];\n'
                '    forks = [ 1, 2 ];\n'
                '  }\n'
                '}\n',
                'P2R3\n',
            ),
            (
                'class Counter {\n'
                '  place src: integer;\n'
                '  place dst: integer;\n'
                '  transition step {\n'
                '    from src: x;\n'
                '    when x > 0;\n'
                '    to src: x - 1;\n'
                '    to dst: x * 10;\n'
                '    action {\n'
                '      print(x);\n'
                '    }\n'
                '  }\n'
                '  initially {\n'
                '    src = [ 3 ];\n'
                '  }\n'
                '}\n',
                '321',
            ),
            (
                'class Base {\n'
                '  integer v = 10;\n'
                '  integer double_v() = v * 2;\n'
                '}\n'
                'class Child extends Base {\n'
                '  integer triple_v() = v * 3;\n'
                '}\n'
                'class Net {\n'
                '  place p: Child;\n'
                '  initially {\n'
                '    c = Child(v=7);\n'
                '    println(c.double_v() + ":" + c.triple_v());\n'
                '  }\n'
                '}\n',
                '14:21\n',
            ),
            (
                emit_loopnpp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'class Bad { transition t { from missing: x; } }\n',
            'class Bad2 extends Missing { }\n',
        ],
    ),
    'mql62004': (
        'Molecular Query Language',
        'Proschak & Schneider 2007 EBNF chemical substructure graph query matcher / CPython WASI',
        'pldb.io/concepts/molecular-query-language.html',
        [
            (
                'MOLECULE freon = "C(-F)(-F)(-F)";\n'
                'MOLECULE ethanol = "C-C-O";\n'
                'QUERY cf3 = "C(-F)(-F)(-F)";\n'
                'PRINTLN(MATCHES(freon, cf3), ":", MATCHES(ethanol, cf3));\n',
                'true:false\n',
            ),
            (
                'MOLECULE benzene = "c1:c:c:c:c:c:1";\n'
                'MOLECULE phenol = "c1:c:c:c:c:c:1-O";\n'
                'QUERY lipo_c = "C[!bound(~Hetero)]";\n'
                'QUERY arom_ring = "c$1:c:c:c:c:c$:1";\n'
                'PRINTLN(MATCHES(benzene, arom_ring), ":", MATCHES(phenol, "c-O"), ":", MATCHES("C-C", lipo_c) if 0 else COUNT(benzene, arom_ring));\n'
                if False else
                'MOLECULE benzene = "c1:c:c:c:c:c:1";\n'
                'MOLECULE phenol = "c1:c:c:c:c:c:1-O";\n'
                'MOLECULE propane = "C-C-C";\n'
                'QUERY lipo_c = "C[!bound(~Hetero)]";\n'
                'QUERY arom_ring = "c$1:c:c:c:c:c$:1";\n'
                'PRINTLN(MATCHES(benzene, arom_ring), ":", MATCHES(phenol, "c-O"), ":", COUNT(propane, lipo_c));\n',
                'true:true:3\n',
            ),
            (
                'MOLECULE ion = "[N+;charge=1,allHydrogens=2]-C-[O;charge=0]";\n'
                'QUERY pos_center = "*[charge > 0] OR N[allHydrogens > 1]";\n'
                'QUERY no_charge = "*[charge > 1]";\n'
                'PRINTLN(MATCHES(ion, pos_center), ":", MATCHES(ion, no_charge));\n',
                'true:false\n',
            ),
            (
                emit_mql('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'MOLECULE bad = "C(C";\n',
            'PRINTLN(MATCHES(missing_mol, "C"));\n',
        ],
    ),
    'pei62004': (
        'PEI',
        'Violard & Perrin 1994 data-parallel equational language over index domains and data fields / CPython WASI',
        'pldb.io/concepts/pei.html',
        [
            (
                'domain D = { i : 0 <= i < 5 };\n'
                'field X[i] on D = i + 1;\n'
                'field Y on D = shift(X, 1) + X;\n'
                'println(Y, " sum=", reduce(+, Y));\n',
                '[3, 5, 7, 9, 5] sum=29\n',
            ),
            (
                'domain R = 1..4;\n'
                'field F[k] on R = k * k;\n'
                'field C on R = cshift(F, -1);\n'
                'println(C[1], ",", C[4], ",prod=", reduce(*, F));\n',
                '16,9,prod=576\n',
            ),
            (
                'domain V = { i : 0 <= i < 3 };\n'
                'field A on V = [10, 20, 30];\n'
                'field B on V = [2, 3, 4];\n'
                'println(sum(A * B));\n',
                '200\n',
            ),
            (
                emit_pei('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'domain D = { i : 0 <= j < 5 };\n',
            'domain D = 0..2;\nfield A on D = [1, 2, 3, 4];\n',
        ],
    ),
    'priz62004': (
        'PRIZ',
        'Tyugu & Mints Structural Synthesis of Programs (specification, var, rel, eq, SSP solver) / CPython WASI',
        'pldb.io/concepts/priz.html',
        [
            (
                'specification Ohm {\n'
                '  var voltage, current, resistance, power: real;\n'
                '  eq voltage = current * resistance;\n'
                '  rel calc_power: voltage, current -> power {\n'
                '    power := voltage * current;\n'
                '  };\n'
                '}\n'
                'voltage := 24;\n'
                'resistance := 6;\n'
                'compute power;\n'
                'println("I=", current, " P=", power);\n',
                'I=4 P=96\n',
            ),
            (
                'specification Rect {\n'
                '  var w, h, area, perim: integer;\n'
                '  eq area = w * h;\n'
                '  rel p: w, h -> perim {\n'
                '    perim := 2 * (w + h);\n'
                '  };\n'
                '}\n'
                'area := 35;\n'
                'w := 5;\n'
                'compute perim;\n'
                'println(h, ":", perim);\n',
                '7:24\n',
            ),
            (
                'specification Chain {\n'
                '  var a, b, c, d: integer;\n'
                '  rel s1: a -> b { b := a + 3; };\n'
                '  rel s2: b -> c { c := b * 2; };\n'
                '  eq d = c - 4;\n'
                '}\n'
                'a := 5;\n'
                'compute d;\n'
                'println(d);\n',
                '12\n',
            ),
            (
                emit_priz('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'specification Unsolv { var x, y: integer; eq x = y + 1; }\ncompute x;\n',
            'specification Zero { var v, i, r: integer; eq v = i * r; }\nv := 10; r := 0; compute i;\n',
        ],
    ),
    'rbcsp62004': (
        'RBCSP',
        'Roper & Barter 1981 Communicating Sequential Processes (process, !, ?, guarded [ [] ], *[, ||) / CPython WASI',
        'foldoc.org/RBCSP',
        [
            (
                'process Client =\n'
                '  var r: integer;\n'
                '  Server ! 21;\n'
                '  Server ? r;\n'
                '  outputln("RES=", r);\n'
                'process Server =\n'
                '  var req: integer;\n'
                '  [ Client ? req -> Client ! (req * 2) ];\n'
                'Client || Server\n',
                'RES=42\n',
            ),
            (
                'process Producer =\n'
                '  var i: integer;\n'
                '  i := 1;\n'
                '  *[ i <= 3 -> Consumer ! i; i := i + 1 ];\n'
                '  Consumer ! 0;\n'
                'process Consumer =\n'
                '  var v, sum: integer;\n'
                '  sum := 0;\n'
                '  Producer ? v;\n'
                '  *[ v != 0 -> sum := sum + v; Producer ? v ];\n'
                '  outputln(sum);\n'
                'Producer || Consumer\n',
                '6\n',
            ),
            (
                'process P =\n'
                '  var x: integer;\n'
                '  x := 10;\n'
                '  [ x < 5 -> outputln("LOW") [] x >= 5 -> outputln("HIGH") ];\n'
                'P\n',
                'HIGH\n',
            ),
            (
                emit_rbcsp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            # Deadlock: A waits on B while B waits on A
            'process A = var x: integer; B ? x;\nprocess B = var y: integer; A ? y;\nA || B\n',
            'process Bad = var x: integer; [ x > 1 -> output("x") ];\nBad\n',
        ],
    ),
    'rhoscript62004': (
        'rhoscript',
        'Nicholas Carlini rhoScript stack-based code-golf language (restoring/*non-restoring blocks, map, fold, puts) / CPython WASI',
        'github.com/carlini/rhoscript',
        [
            (
                '5 range (48 add) map list-to-string puts "\\n" puts\n',
                '01234\n',
            ),
            (
                '5 range first-and-rest 1 add swap sum add print\n',
                '11\n',
            ),
            (
                '2 4 swap divide 3 4 unrot rot rot add swap subtract 2 drop print\n'
                '5 range 0 (add) fold print\n',
                '1\n10\n',
            ),
            (
                emit_rhoscript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '1 0 divide\n',
            'unknown_cmd_xyz\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62004a.py', k], tests, ref)
