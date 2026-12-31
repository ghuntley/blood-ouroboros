import string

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


def emit_antlr(raw):
    left, right = raw.split(D)
    parts = ['grammar Emit;\nstart : {\n']
    for ch in _chunk(left):
        parts.append('System.out.print("' + _esc_dq(ch) + '");\n')
    parts.append('System.out.print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('System.out.print("' + _esc_dq(ch) + '");\n')
    parts.append('} ;\n')
    return _make_source(raw, ''.join(parts), 'antlr60000')


def _csmp_emit_chunk(lbl, s):
    if not s:
        return ''
    fmt_items = []
    write_args = []
    buf = []

    def flush_buf():
        if buf:
            fmt_items.append("'" + ''.join(buf).replace("'", "''") + "'")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush_buf()
            fmt_items.append('/')
        elif o < 32 or o >= 127:
            flush_buf()
            fmt_items.append('A1')
            write_args.append(f'CHAR({o})')
        else:
            buf.append(ch)
    flush_buf()
    fmt_items.append('$')
    args_str = ' ' + ', '.join(write_args) if write_args else ''
    return f"WRITE (6, {lbl}){args_str}\n{lbl} FORMAT({','.join(fmt_items)})\n"


def emit_csmp(raw):
    left, right = raw.split(D)
    parts = ['INITIAL\nNOSORT\n']
    lbl = 100
    for ch in _chunk(left):
        parts.append(_csmp_emit_chunk(lbl, ch))
        lbl += 1
    parts.append(f"WRITE (6, {lbl})\n{lbl} FORMAT('{D}',$)\n")
    lbl += 1
    for ch in _chunk(right):
        parts.append(_csmp_emit_chunk(lbl, ch))
        lbl += 1
    parts.append('END\nTIMER FINTIM=0.0,DELT=1.0\nENDJOB\n')
    return _make_source(raw, ''.join(parts), 'csmp60000')


def emit_rteuclid(raw):
    left, right = raw.split(D)
    parts = ['realTimeUnit := 1.0\nvar Emit: module\nbegin\n']
    for ch in _chunk(left):
        parts.append('  put "' + _esc_dq(ch) + '" ..\n')
    parts.append('  put "' + D + '" ..\n')
    for ch in _chunk(right):
        parts.append('  put "' + _esc_dq(ch) + '" ..\n')
    parts.append('end Emit\n')
    return _make_source(raw, ''.join(parts), 'rteuclid60000')


def emit_mml(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('OUT-TEXT:TEXT="' + _esc_dq(ch) + '",NL=NO;\n')
    parts.append('OUT-TEXT:TEXT="' + D + '",NL=NO;\n')
    for ch in _chunk(right):
        parts.append('OUT-TEXT:TEXT="' + _esc_dq(ch) + '",NL=NO;\n')
    return _make_source(raw, ''.join(parts), 'mml60000')


def emit_legol(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('DISPLAY "' + _esc_dq(ch) + '";\n')
    parts.append('DISPLAY "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('DISPLAY "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'legol60000')


def emit_hybrid(raw):
    left, right = raw.split(D)
    parts = ['type Emit: object {\nop main: () {\n']
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('}\n}\n')
    return _make_source(raw, ''.join(parts), 'hybrid60000')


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
    'antlr60000': emit_antlr,
    'csmp60000': emit_csmp,
    'rteuclid60000': emit_rteuclid,
    'mml60000': emit_mml,
    'legol60000': emit_legol,
    'hybrid60000': emit_hybrid,
}

SPECS = {
    'antlr60000': (
        'ANTLR',
        'ANTLR 4 grammar lexer, recursive-descent parser and semantic actions / CPython WASI',
        'en.wikipedia.org/wiki/ANTLR',
        [
            (
                'grammar Calc;\n'
                '// @input 2+3*4\n'
                'prog : e=expr { System.out.println("Res=" + $e.val); } ;\n'
                'expr returns [int val] : a=term { $val = $a.val; } (\'+\' b=term { $val = $val + $b.val; })* ;\n'
                'term returns [int val] : a=atom { $val = $a.val; } (\'*\' b=atom { $val = $val * $b.val; })* ;\n'
                'atom returns [int val] : INT { $val = Integer.parseInt($INT.text); } ;\n'
                'INT : [0-9]+ ;\n'
                'WS : [ \\t]+ -> skip ;\n',
                'Res=14\n',
            ),
            (
                'grammar Assign;\n'
                '/*@input\nlet x = 10; let y = 25;\n*/\n'
                'prog : stmt+ ;\n'
                'stmt : \'let\' ID \'=\' INT \';\' { System.out.println($ID.text + "=" + $INT.text); } ;\n'
                'ID : [a-zA-Z_][a-zA-Z0-9_]* ;\n'
                'INT : [0-9]+ ;\n'
                'WS : [ \\t\\r\\n]+ -> skip ;\n',
                'x=10\ny=25\n',
            ),
            (
                'grammar Greet;\n'
                'start : { System.out.print("ANTLR"); System.out.println(4); } ;\n',
                'ANTLR4\n',
            ),
            (
                emit_antlr('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'grammar Broken;\nstart : MISSING ;\n',
    ),
    'csmp60000': (
        'CSMP',
        'IBM S/360 CSMP continuous simulation, INTGRL, sorted DYNAMIC equations and NOSORT WRITE/FORMAT / CPython WASI',
        'en.wikipedia.org/wiki/IBM_CSMP',
        [
            (
                'TITLE EXP DECAY\n'
                'CONSTANT K=2.0\n'
                'DYNAMIC\n'
                'DX = -K * X\n'
                'X = INTGRL(1.0, DX)\n'
                'TIMER FINTIM=1.0, DELT=0.25, PRDEL=0.5\n'
                'METHOD RKSFX\n'
                'PRINT X\n'
                'END\n'
                'ENDJOB\n',
                'TITLE EXP DECAY\n'
                'TIME X\n'
                '0.0000 1.0000\n'
                '0.5000 0.3682\n'
                '1.0000 0.1355\n',
            ),
            (
                'CONSTANT A=3.0\n'
                'DYNAMIC\n'
                'Y = Z + 1.0\n'
                'Z = A * 2.0\n'
                'TIMER FINTIM=0.0, DELT=1.0, PRDEL=1.0\n'
                'PRINT Y, Z\n'
                'END\n'
                'ENDJOB\n',
                'TIME Y Z\n'
                '0.0000 7.0000 6.0000\n',
            ),
            (
                'INITIAL\n'
                'CONSTANT X=15.0\n'
                'Y = LIMIT(0.0, 10.0, X)\n'
                'NOSORT\n'
                'IF (Y .EQ. 10.0) WRITE (6, 10) Y\n'
                '10 FORMAT(\'CLAMP=\', F4.1)\n'
                'END\n'
                'TIMER FINTIM=0.0, DELT=1.0\n'
                'ENDJOB\n',
                'CLAMP=10.0\n',
            ),
            (
                emit_csmp("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'DYNAMIC\nA = B + 1.0\nB = A + 1.0\nEND\nENDJOB\n',
    ),
    'rteuclid60000': (
        'Real-Time Euclid',
        'Time-bounded module, procedure, periodic frame process, bounded loop and put output / CPython WASI',
        'pldb.io/concepts/real-time-euclid.html',
        [
            (
                'realTimeUnit := 1.0\n'
                'var Acc: module\n'
                'var total: integer := 0\n'
                'procedure AddStep(var s: integer, delta: integer)\n'
                'begin\n'
                '  s := s + delta\n'
                'end AddStep\n'
                'begin\n'
                '  loop 5 times\n'
                '    AddStep(total, 2)\n'
                '    exit when total >= 6\n'
                '  end loop\n'
                '  put "Sum=", total\n'
                'end Acc\n',
                'Sum=6\n',
            ),
            (
                'realTimeUnit := 1.0\n'
                'var Sched: module\n'
                'var tag: string := "OK"\n'
                'process P1: periodic frame 60 first activation atTime 20\n'
                'import (tag)\n'
                'begin\n'
                '  put "P1(", tag, ")"\n'
                'end P1\n'
                'process P2: periodic frame 30 first activation atTime 10\n'
                'import (tag)\n'
                'begin\n'
                '  put "P2;" ..\n'
                'end P2\n'
                'end Sched\n',
                'P2;P1(OK)\n',
            ),
            (
                'realTimeUnit := 1.0\n'
                'var Math: module\n'
                'function Double(x: integer): integer\n'
                'begin\n'
                '  return x * 2\n'
                'end Double\n'
                'begin\n'
                '  if Double(7) = 14 then\n'
                '    put 14\n'
                '  else\n'
                '    put 0\n'
                '  end if\n'
                'end Math\n',
                '14\n',
            ),
            (
                emit_rteuclid('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'realTimeUnit := 1.0\nvar Bad: module\nbegin\n  loop put "x" end loop\nend Bad\n',
    ),
    'mml60000': (
        'MML',
        'ITU-T Z.300 Man-Machine Language commands, ranges (&&), lists (&) and formatted OAM responses / CPython WASI',
        'en.wikipedia.org/wiki/Man-machine_language',
        [
            (
                'ADD-SUB:DN=5551234,CAT=RES,COS=2;\n'
                'MOD-SUB:DN=5551234,COS=5;\n'
                'DISP-SUB:DN=5551234;\n',
                'SUB DN=5551234 CAT=RES COS=5\n',
            ),
            (
                'BLOC-TRK:TRK=TRK10&&TRK12,REASON=MAINT;\n'
                'UNBL-TRK:TRK=TRK11;\n'
                'DISP-TRK:TRK=TRK10&&TRK12;\n',
                'TRK10 BLOCKED(MAINT)\nTRK11 IDLE\nTRK12 BLOCKED(MAINT)\n',
            ),
            (
                'SET-PAR:NAME=A,VAL=6;\n'
                'SET-PAR:NAME=B,VAL=7;\n'
                'CALC-PAR:NAME=C,OP=MUL,A=A,B=B;\n'
                'DISP-PAR:NAME=C;\n',
                'C=42\n',
            ),
            (
                emit_mml('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'DISP-SUB:DN=9999999;\n',
    ),
    'legol60000': (
        'LEGOL',
        'LEGOL-2.0 temporal-relational entities, while interval intersection and legal rules / CPython WASI',
        'pldb.io/concepts/legol.html',
        [
            (
                'ENTITY Citizen(person, country);\n'
                'ENTITY Resident(person, city);\n'
                'ASSERT Citizen(Alice, UK) FROM 1990 TO 2050;\n'
                'ASSERT Resident(Alice, London) FROM 2005 TO 2020;\n'
                'LET Local = Citizen WHILE Resident;\n'
                'PRINT Local;\n',
                'Local(Alice, UK, London) [2005, 2020]\n',
            ),
            (
                'ENTITY Employed(person, org);\n'
                'ENTITY OnLeave(person, org);\n'
                'ASSERT Employed(Bob, Acme) FROM 2000 TO 2010;\n'
                'ASSERT OnLeave(Bob, Acme) FROM 2003 TO 2006;\n'
                'LET Active = Employed NOT OnLeave;\n'
                'PRINT Active;\n',
                'Active(Bob, Acme) [2000, 2003]\nActive(Bob, Acme) [2006, 2010]\n',
            ),
            (
                'ENTITY Adult(person);\n'
                'ENTITY Eligible(person);\n'
                'ENTITY Voter(person);\n'
                'ASSERT Adult(Eve) FROM 18 TO 90;\n'
                'ASSERT Eligible(Eve) FROM 21 TO 65;\n'
                'RULE Register WHENEVER Adult WHILE Eligible THEN ASSERT Voter(person);\n'
                'PRINT Voter;\n',
                'Voter(Eve) [21, 65]\n',
            ),
            (
                emit_legol('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'ENTITY P(x);\nASSERT P(A) FROM 2020 TO 2010;\n',
    ),
    'hybrid60000': (
        'Hybrid',
        'Active objects, op methods, DELAY/SIGNAL delay queues and Delegate / CPython WASI',
        'pldb.io/concepts/hybrid.html',
        [
            (
                'type Main: object {\n'
                '  queue q;\n'
                '  op main: () {\n'
                '    DELAY(q, write("B"));\n'
                '    write("A");\n'
                '    SIGNAL(q);\n'
                '    writeln("");\n'
                '  }\n'
                '}\n',
                'AB\n',
            ),
            (
                'type Worker: object {\n'
                '  op compute: (x, y) {\n'
                '    return x * y;\n'
                '  }\n'
                '}\n'
                'type Main: object {\n'
                '  op main: () {\n'
                '    var w = new Worker();\n'
                '    var f = Delegate(w.compute(6, 7));\n'
                '    writeln(await(f));\n'
                '  }\n'
                '}\n',
                '42\n',
            ),
            (
                'type Main: object {\n'
                '  var acc: int = 1;\n'
                '  op main: () {\n'
                '    var i = 1;\n'
                '    while i <= 5 do\n'
                '      acc = acc * i;\n'
                '      i = i + 1;\n'
                '    end\n'
                '    writeln(acc);\n'
                '  }\n'
                '}\n',
                '120\n',
            ),
            (
                emit_hybrid('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'type Main: object { op main: () { SIGNAL(missingQueue); } }\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60000a.py', k], tests, ref)
