"""Module contract for exp620 lane 24: Portal langage, MetaH, RAMIS II, M6, Matchmaker, Relational Language, plumb, OOZE."""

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


def emit_portal(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['MODULE Emit;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('  WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('END Emit.\n')
    return _make_source(raw, ''.join(parts), 'portal62024')


def emit_metah(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'metah62024')


def emit_ramis(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('SAY "' + _esc_dq(ch) + '"\n')
    parts.append('SAY "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('SAY "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'ramis62024')


def _esc_m6(s: str) -> str:
    return s.replace('#', '##').replace('<', '#ch,60:').replace('>', '#ch,62:')


def emit_m6(raw: str) -> Source:
    left, right = raw.split(D)
    return _make_source(raw, _esc_m6(left) + D + _esc_m6(right), 'm662024')


def emit_matchmaker(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['subsystem Emit 100;\n']
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'matchmaker62024')


def emit_rellang(raw: str) -> Source:
    left, right = raw.split(D)
    calls = [f'write("{_esc_dq(ch)}")' for ch in _chunk(left)]
    calls.append(f'write("{D}")')
    calls.extend(f'write("{_esc_dq(ch)}")' for ch in _chunk(right))
    return _make_source(raw, 'solve ' + ', '.join(calls) + '.\n', 'rellang62024')


def emit_plumb(raw: str) -> Source:
    left, right = raw.split(D)
    calls = [f'(emit , "{_esc_dq(ch)}")' for ch in _chunk(left)]
    calls.append(f'(emit , "{D}")')
    calls.extend(f'(emit , "{_esc_dq(ch)}")' for ch in _chunk(right))
    expr = calls[-1]
    for c in reversed(calls[:-1]):
        expr = f'(seq , {c} , {expr})'
    return _make_source(raw, expr + '\n', 'plumb62024')


def emit_ooze(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'ooze62024')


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
    'portal62024': emit_portal,
    'metah62024': emit_metah,
    'ramis62024': emit_ramis,
    'm662024': emit_m6,
    'matchmaker62024': emit_matchmaker,
    'rellang62024': emit_rellang,
    'plumb62024': emit_plumb,
    'ooze62024': emit_ooze,
}

SPECS = {
    'portal62024': (
        'Portal langage',
        'Landis & Gyr 1978 real-time concurrent language: MODULE, MONITOR, PROCESS, SIGNAL, WAIT and SEND / CPython WASI',
        'https://en.wikipedia.org/wiki/Portal_(langage)',
        [
            (
                'MODULE SyncTest;\n'
                '  MONITOR Channel;\n'
                '    VAR val: INTEGER;\n'
                '        ready: BOOLEAN;\n'
                '        sig: SIGNAL;\n'
                '    PROCEDURE Put(x: INTEGER);\n'
                '    BEGIN\n'
                '      val := x;\n'
                '      ready := TRUE;\n'
                '      SEND(sig);\n'
                '    END Put;\n'
                '    PROCEDURE Get(VAR x: INTEGER);\n'
                '    BEGIN\n'
                '      WHILE NOT ready DO\n'
                '        WAIT(sig);\n'
                '      END;\n'
                '      x := val;\n'
                '      ready := FALSE;\n'
                '    END Get;\n'
                '  BEGIN\n'
                '    ready := FALSE;\n'
                '  END Channel;\n'
                '  PROCESS Consumer;\n'
                '    VAR got: INTEGER;\n'
                '  BEGIN\n'
                '    Channel.Get(got);\n'
                '    WRITELN("GOT=", got);\n'
                '  END Consumer;\n'
                '  PROCESS Producer;\n'
                '  BEGIN\n'
                '    Channel.Put(42);\n'
                '  END Producer;\n'
                'BEGIN\n'
                'END SyncTest.\n',
                'GOT=42\n',
            ),
            (
                'MODULE LoopDemo;\n'
                '  VAR i, sum: INTEGER;\n'
                'BEGIN\n'
                '  i := 1; sum := 0;\n'
                '  LOOP\n'
                '    EXIT WHEN i > 5;\n'
                '    sum := sum + i;\n'
                '    i := i + 1;\n'
                '  END;\n'
                '  WRITELN(sum);\n'
                'END LoopDemo.\n',
                '15\n',
            ),
            (
                'MODULE Fact;\n'
                '  PROCEDURE Calc(n: INTEGER; VAR out: INTEGER);\n'
                '    VAR k: INTEGER;\n'
                '  BEGIN\n'
                '    k := 1; out := 1;\n'
                '    WHILE k <= n DO\n'
                '      out := out * k;\n'
                '      k := k + 1;\n'
                '    END;\n'
                '  END Calc;\n'
                '  VAR r: INTEGER;\n'
                'BEGIN\n'
                '  Calc(6, r);\n'
                '  WRITELN(r);\n'
                'END Fact.\n',
                '720\n',
            ),
            (
                emit_portal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'MODULE Dead;\n'
            '  MONITOR M;\n'
            '    VAR s: SIGNAL;\n'
            '    PROCEDURE Block;\n'
            '    BEGIN\n'
            '      WAIT(s);\n'
            '    END Block;\n'
            '  END M;\n'
            '  PROCESS P;\n'
            '  BEGIN\n'
            '    M.Block;\n'
            '  END P;\n'
            'END Dead.\n',
            'MODULE Bad;\nBEGIN\n  x := 1;\n',
        ],
    ),
    'metah62024': (
        'MetaH',
        'Honeywell real-time avionics ADL: process ports, modes, connections and schedulability verification / CPython WASI',
        'https://pldb.io/concepts/metah.html',
        [
            (
                'process Sensor\n'
                '  out data port reading;\n'
                '  period = 20;\n'
                '  wcet = 4;\n'
                'end Sensor;\n'
                'process Guidance\n'
                '  in data port reading;\n'
                '  period = 20;\n'
                '  wcet = 8;\n'
                'end Guidance;\n'
                'system FlightControl\n'
                '  process s1 : Sensor;\n'
                '  process g1 : Guidance;\n'
                '  mode Cruise : s1, g1;\n'
                '  mode Idle : s1;\n'
                '  connections\n'
                '    (Cruise) : s1.reading -> g1.reading;\n'
                '  check FlightControl;\n'
                'end FlightControl;\n',
                'FlightControl SCHEDULABLE (Cruise:0.60, Idle:0.20)\n',
            ),
            (
                'process Timer\n'
                '  out event port tick;\n'
                '  period = 10;\n'
                '  deadline = 10;\n'
                '  wcet = 2;\n'
                'end Timer;\n'
                'process Logger\n'
                '  in event port tick;\n'
                '  period = 10;\n'
                '  wcet = 3;\n'
                'end Logger;\n'
                'system Telemetry\n'
                '  process t : Timer;\n'
                '  process l : Logger;\n'
                '  connections\n'
                '    t.tick -> l.tick;\n'
                'end Telemetry;\n'
                'check Telemetry;\n',
                'Telemetry SCHEDULABLE (DEFAULT:0.50)\n',
            ),
            (
                'println("MetaH:", 1988);\n',
                'MetaH:1988\n',
            ),
            (
                emit_metah('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'process Heavy\n  period = 10;\n  wcet = 6;\nend Heavy;\n'
            'system Overload\n  process a : Heavy;\n  process b : Heavy;\n  check Overload;\nend Overload;\n',
            'process A\n  out data port x;\nend A;\n'
            'process B\n  in event port y;\nend B;\n'
            'system Mismatch\n  process a : A;\n  process b : B;\n  connections a.x -> b.y;\n  check Mismatch;\nend Mismatch;\n',
        ],
    ),
    'ramis62024': (
        'RAMIS II',
        'Mathematica Products 4GL database & report generator: FILE, INSERT, TABLE FILE, SUM, PRINT, BY and WHERE / CPython WASI',
        'https://en.wikipedia.org/wiki/RAMIS',
        [
            (
                'FILE SALES FIELDS DEPT, AMOUNT\n'
                'INSERT INTO SALES VALUES ("ENG", 100)\n'
                'INSERT INTO SALES VALUES ("HR", 40)\n'
                'INSERT INTO SALES VALUES ("ENG", 50)\n'
                'TABLE FILE SALES\n'
                'HEADING "SALES BY DEPT"\n'
                'SUM AMOUNT\n'
                'BY DEPT\n'
                'END\n',
                'SALES BY DEPT\nDEPT AMOUNT\nENG 150\nHR 40\n',
            ),
            (
                'FILE EMP FIELDS NAME, GRADE, PAY\n'
                'INSERT INTO EMP VALUES ("Ada", 2, 120)\n'
                'INSERT INTO EMP VALUES ("Bob", 1, 80)\n'
                'INSERT INTO EMP VALUES ("Cay", 2, 150)\n'
                'TABLE FILE EMP\n'
                'PRINT NAME AND PAY\n'
                'BY GRADE\n'
                'WHERE GRADE == 2\n'
                'END\n',
                'GRADE NAME PAY\n2 Ada 120\n2 Cay 150\n',
            ),
            (
                'FILE INV FIELDS QTY\n'
                'INSERT INTO INV VALUES (12)\n'
                'INSERT INTO INV VALUES (30)\n'
                'TABLE FILE INV\n'
                'SUM QTY\n'
                'END\n',
                'QTY\n42\n',
            ),
            (
                emit_ramis('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'TABLE FILE MISSING\nPRINT X\nEND\n',
            'FILE A FIELDS X\nINSERT INTO A VALUES (1, 2)\n',
        ],
    ),
    'm662024': (
        'M6',
        'Andrew Hall 1972 Bell Labs macro processor: #def, positional #1..#n, #eval, #ifeq, #substr and <...> quotes / CPython WASI',
        'https://www.bell-labs.com/usr/dmr/www/man31.pdf',
        [
            (
                '#def,fact,<#ifeq,#1,0,1,<#eval,#1*#fact,#eval,#1-1:::>:>:#fact,5:',
                '120',
            ),
            (
                '#def,greet,<Hello #1!>:<<#greet,World>> -> #greet,M6:',
                '<#greet,World> -> Hello M6!',
            ),
            (
                '#substr,abcdef,2,3:-#len,hello:',
                'bcd-5',
            ),
            (
                emit_m6('a#b<c>\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a#b<c>\nd\nZ',
            ),
        ],
        [
            '#missing,1:',
            '<unclosed',
        ],
    ),
    'matchmaker62024': (
        'Matchmaker',
        'CMU Mach/Accent RPC IDL: subsystem message IDs, typed in/out parameters, server impls and call dispatch / CPython WASI',
        'https://www.cs.cmu.edu/afs/cs/project/mach/public/www/mach.html',
        [
            (
                'subsystem math 200;\n'
                'type count_t = int;\n'
                'routine add(in a : count_t; in b : count_t; out sum : count_t);\n'
                'simpleroutine log_ok(in tag : string);\n'
                'server add {\n'
                '  sum = a + b;\n'
                '}\n'
                'server log_ok {\n'
                '  writeln("LOG:", tag);\n'
                '}\n'
                'call add(19, 23);\n'
                'call log_ok("done");\n',
                'RPC#200 add(sum=42)\nLOG:done\nMSG#201 log_ok -> OK\n',
            ),
            (
                'subsystem auth 500;\n'
                'routine check(in user : string; out ok : int);\n'
                'server check {\n'
                '  ok = 1;\n'
                '}\n'
                'call check("alice");\n',
                'RPC#500 check(ok=1)\n',
            ),
            (
                'subsystem io 10;\n'
                'write("Mach");\n'
                'writeln(1985);\n',
                'Mach1985\n',
            ),
            (
                emit_matchmaker('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'subsystem bad 100;\nsimpleroutine f(out x : int);\n',
            'subsystem bad 100;\nroutine f(in x : int);\nserver f { x = 1; }\ncall f("wrong");\n',
        ],
    ),
    'rellang62024': (
        'Relational Language',
        'Clark & Gregory 1981 parallel logic language: ?/^ mode declarations, guarded committed-choice clauses and streams / CPython WASI',
        'https://doi.org/10.1145/800223.806776',
        [
            (
                'mode max(?, ?, ^).\n'
                'max(X, Y, X) <- X >= Y | true.\n'
                'max(X, Y, Y) <- X < Y | true.\n'
                'solve max(14, 29, M), writeln(M).\n',
                '29\n',
            ),
            (
                'mode append(?, ?, ^).\n'
                'append([], Ys, Ys).\n'
                'append([X|Xs], Ys, [X|Zs]) <- append(Xs, Ys, Zs).\n'
                'solve append([1, 2], [3, 4], R), writeln(R).\n',
                '[1, 2, 3, 4]\n',
            ),
            (
                'mode fact(?, ^).\n'
                'fact(0, 1) <- true | true.\n'
                'fact(N, F) <- N > 0 | N1 is N - 1, fact(N1, F1), F is N * F1.\n'
                'solve fact(5, Res), writeln(Res).\n',
                '120\n',
            ),
            (
                emit_rellang('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'mode p(?, ^).\np(1, 2).\nsolve p(X, 2).\n',
            'solve missing(1).\n',
        ],
    ),
    'plumb62024': (
        'plumb',
        'Chris Warburton De Bruijn point-free lambda calculus DSL: [...] abstractions, integer indices and , application / CPython WASI',
        'http://chriswarbo.net/plumb',
        [
            (
                '# Church numeral 3 = [[1, (1, (1, 0))]] applied to succ and zero\n'
                '[[1 , (1 , (1 , 0))]] , succ , zero\n',
                '3\n',
            ),
            (
                '# Combinator flip = [[[2, 0, 1]]] flips argument order: (3 * 2) + 2 = 8\n'
                '[[[2 , 0 , 1]]] , [add , (mul , 0 , (succ , one))] , (succ , one) , (succ , (succ , one))\n',
                '8\n',
            ),
            (
                '# Identity [0] and const [[1]]\n'
                'seq , (print , ([0] , (succ , (succ , one)))) , (print , ([[1]] , (add , one , one) , (succ , one)))\n',
                '3\n2\n',
            ),
            (
                emit_plumb('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '[1]\n',
            'unknown_prim\n',
        ],
    ),
    'ooze62024': (
        'OOZE',
        'Alencar & Goguen 1991 Object-Oriented Z Environment: state schemas, invariants, pre/postconditions and primed vars / CPython WASI',
        'https://doi.org/10.1007/BFb0057022',
        [
            (
                'class Counter {\n'
                '  state {\n'
                '    val : int;\n'
                '    inv : val >= 0;\n'
                '  }\n'
                '  init { val := 0; }\n'
                '  op inc(d : int) {\n'
                '    pre : d > 0;\n'
                '    post : val\' = val + d;\n'
                '  }\n'
                '}\n'
                'new Counter as c;\n'
                'c.inc(5);\n'
                'c.inc(7);\n'
                'println(c.val);\n',
                '12\n',
            ),
            (
                'class Account {\n'
                '  state {\n'
                '    bal : int;\n'
                '    inv : bal >= 0;\n'
                '  }\n'
                '  init { bal := 100; }\n'
                '  op withdraw(amt : int) {\n'
                '    pre : amt > 0 and amt <= bal;\n'
                '    post : bal\' = bal - amt;\n'
                '  }\n'
                '}\n'
                'class Savings inherits Account {\n'
                '  op addInterest() {\n'
                '    post : bal\' = bal + 10;\n'
                '  }\n'
                '}\n'
                'new Savings as s;\n'
                's.withdraw(35);\n'
                's.addInterest();\n'
                'println(s.bal);\n',
                '75\n',
            ),
            (
                'class Pair {\n'
                '  state { a : int; b : int; }\n'
                '  init { a := 3; b := 9; }\n'
                '  op swap() {\n'
                '    post : a\' = b;\n'
                '    post : b\' = a;\n'
                '  }\n'
                '}\n'
                'new Pair as p;\n'
                'p.swap();\n'
                'println(p.a, ",", p.b);\n',
                '9,3\n',
            ),
            (
                emit_ooze('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'class Safe {\n  state { x : int; inv : x >= 0; }\n  init { x := 1; }\n  op dec(n : int) { post : x\' = x - n; }\n}\nnew Safe as s;\ns.dec(5);\n',
            'class Guard {\n  state { x : int; }\n  init { x := 0; }\n  op step(d : int) { pre : d > 0; post : x\' = x + d; }\n}\nnew Guard as g;\ng.step(0);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62024a.py', k], tests, ref)
