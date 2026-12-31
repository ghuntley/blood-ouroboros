import json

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


def emit_lexon(raw):
    left, right = raw.split(D)
    parts = ['LEX Emit.\nChapter: Emit.\n']
    for ch in _chunk(left):
        parts.append('The Contract emits "' + _esc_dq(ch) + '".\n')
    parts.append('The Contract emits "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('The Contract emits "' + _esc_dq(ch) + '".\n')
    return _make_source(raw, ''.join(parts), 'lexon62002')


def emit_odrl(raw):
    left, right = raw.split(D)
    targets = _chunk(left) + [D] + _chunk(right)
    doc = (
        '{"@context":"http://www.w3.org/ns/odrl.jsonld","@type":"Set",'
        '"uid":"emit","permission":[{"action":"emit","target":'
        + json.dumps(targets)
        + '}]}\n'
    )
    return _make_source(raw, doc, 'odrl62002')


def _ada_expr(s):
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append('"' + ''.join(buf).replace('"', '""') + '"')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            parts.append(f"Character'Val({o})")
        else:
            buf.append(ch)
    flush()
    return ' & '.join(parts) if parts else '""'


def emit_ravenscar(raw):
    left, right = raw.split(D)
    parts = ['procedure Emit is\n   pragma Profile (Ravenscar);\nbegin\n']
    for ch in _chunk(left):
        parts.append(f'   Put ({_ada_expr(ch)});\n')
    parts.append(f'   Put ("{D}");\n')
    for ch in _chunk(right):
        parts.append(f'   Put ({_ada_expr(ch)});\n')
    parts.append('end Emit;\n')
    return _make_source(raw, ''.join(parts), 'ravenscar62002')


def emit_mic1(raw):
    left, right = raw.split(D)
    parts = ['.data 0x1000\n']
    for ch in _chunk(left):
        parts.append('.ascii "' + _esc_dq(ch) + '"\n')
    parts.append('.ascii "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('.ascii "' + _esc_dq(ch) + '"\n')
    parts.append('.byte 0\n.text\nMain1: H = 0x1000;\n       MAR = -3; MDR = H; wr;\n       halt;\n')
    return _make_source(raw, ''.join(parts), 'mic162002')


def emit_optran(raw):
    left, right = raw.split(D)
    parts = ['t-unit Emit;\nTREE GRAMMAR\n    Out ::= Leaf(Str).\n']
    for ch in _chunk(left):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('PRINT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'optran62002')


def _sq_items(s, chr_fn):
    items = []
    buf = []

    def flush():
        if buf:
            items.append("'" + ''.join(buf).replace("'", "''") + "'")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            items.append(f'{chr_fn}({o})')
        else:
            buf.append(ch)
    flush()
    return items


def emit_pl8(raw):
    left, right = raw.split(D)
    parts = ['EMIT: PROC OPTIONS(MAIN);\n']
    for ch in _chunk(left):
        items = _sq_items(ch, 'BYTE')
        if items:
            parts.append('  PUT EDIT(' + ','.join(items) + ') (A);\n')
    parts.append(f"  PUT EDIT('{D}') (A);\n")
    for ch in _chunk(right):
        items = _sq_items(ch, 'BYTE')
        if items:
            parts.append('  PUT EDIT(' + ','.join(items) + ') (A);\n')
    parts.append('END EMIT;\n')
    return _make_source(raw, ''.join(parts), 'pl862002')


def emit_sstar(raw):
    left, right = raw.split(D)
    parts = ['program Emit;\nbegin\n']
    for ch in _chunk(left):
        items = _sq_items(ch, 'chr')
        if items:
            parts.append('  write(' + ','.join(items) + ');\n')
    parts.append(f"  write('{D}');\n")
    for ch in _chunk(right):
        items = _sq_items(ch, 'chr')
        if items:
            parts.append('  write(' + ','.join(items) + ');\n')
    parts.append('end.\n')
    return _make_source(raw, ''.join(parts), 'sstar62002')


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
    'lexon62002': emit_lexon,
    'odrl62002': emit_odrl,
    'ravenscar62002': emit_ravenscar,
    'mic162002': emit_mic1,
    'optran62002': emit_optran,
    'pl862002': emit_pl8,
    'sstar62002': emit_sstar,
}

SPECS = {
    'lexon62002': (
        'Lexon',
        'Controlled Natural Language smart contract language with LEX/Chapter, actor roles, pays, appoints, may pay and emits / CPython WASI',
        'lexon.tech',
        [
            (
                'LEX Escrow.\n'
                '"Payer" is a person.\n'
                '"Payee" is a person.\n'
                '"Arbiter" is a person.\n'
                '"Escrow" is an amount.\n'
                '"Fee" is an amount.\n'
                'Chapter: Pay In.\n'
                'The Payer pays 100 into Escrow, appoints the Payee, and fixes the Fee to 10.\n'
                'Chapter: Pay Out.\n'
                'The Arbiter may pay from Escrow Fee to Arbiter.\n'
                'The Arbiter may pay from Escrow 90 to Payee.\n'
                'Chapter: Audit.\n'
                'The Contract logs Payee.\n'
                'The Contract logs Arbiter.\n'
                'COMMENT @call Pay In: Payer\n'
                'COMMENT @call Pay Out: Arbiter\n'
                'COMMENT @call Audit: Contract\n',
                'Payee=90\nArbiter=10\n',
            ),
            (
                'LEX Threshold.\n'
                '"Balance" is an amount of 50.\n'
                '"Bonus" is an amount.\n'
                'Chapter: Check.\n'
                'If Balance is greater than 25 then The Contract fixes the Bonus to 15.\n'
                'The Contract logs Bonus.\n',
                'Bonus=15\n',
            ),
            (
                'LEX Greet.\n'
                'Chapter: Main.\n'
                'The Contract logs "Lexon CNL".\n',
                'Lexon CNL\n',
            ),
            (
                emit_lexon('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'LEX Bad.\n"Escrow" is an amount of 10.\nChapter: Drain.\nThe Payer may pay from Escrow 50 to Payer.\nCOMMENT @call Drain: Payer\n',
    ),
    'odrl62002': (
        'ODRL',
        'W3C Open Digital Rights Language JSON-LD policy evaluator with permission, prohibition, duty and constraint checks / CPython WASI',
        'en.wikipedia.org/wiki/ODRL',
        [
            (
                json.dumps({
                    "@context": "http://www.w3.org/ns/odrl.jsonld",
                    "@type": "Offer",
                    "uid": "http://example.com/policy/001",
                    "permission": [
                        {
                            "target": "http://example.com/song.mp3",
                            "assignee": "alice",
                            "action": "play",
                            "constraint": [{"leftOperand": "count", "operator": "lteq", "rightOperand": 3}],
                        }
                    ],
                    "prohibition": [
                        {"target": "http://example.com/song.mp3", "assignee": "alice", "action": "distribute"}
                    ],
                    "requests": [
                        {"assignee": "alice", "action": "play", "target": "http://example.com/song.mp3", "context": {"count": 2}},
                        {"assignee": "alice", "action": "play", "target": "http://example.com/song.mp3", "context": {"count": 5}},
                        {"assignee": "alice", "action": "distribute", "target": "http://example.com/song.mp3", "context": {}},
                    ],
                }),
                'ALLOW alice play http://example.com/song.mp3\n'
                'DENY alice play http://example.com/song.mp3 (no-permission)\n'
                'DENY alice distribute http://example.com/song.mp3 (prohibited)\n',
            ),
            (
                json.dumps({
                    "@context": "http://www.w3.org/ns/odrl.jsonld",
                    "@type": "Agreement",
                    "uid": "http://example.com/policy/002",
                    "permission": [
                        {
                            "target": "dataset1",
                            "assignee": "bob",
                            "action": "use",
                            "duty": [{"action": "compensate"}],
                        }
                    ],
                    "requests": [
                        {"assignee": "bob", "action": "use", "target": "dataset1", "context": {"fulfilledDuties": []}},
                        {"assignee": "bob", "action": "use", "target": "dataset1", "context": {"fulfilledDuties": ["compensate"]}},
                    ],
                }),
                'DENY bob use dataset1 (duty:compensate)\n'
                'ALLOW bob use dataset1\n',
            ),
            (
                json.dumps({
                    "@context": "http://www.w3.org/ns/odrl.jsonld",
                    "@type": "Set",
                    "uid": "http://example.com/policy/003",
                    "permission": [{"target": "doc1", "assignee": "carol", "action": "read"}],
                    "requests": [{"assignee": "carol", "action": "read", "target": "doc1"}],
                }),
                'ALLOW carol read doc1\n',
            ),
            (
                emit_odrl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '{"@type":"Set","requests":[{"assignee":"x","action":"read","target":"y"}]}',
    ),
    'ravenscar62002': (
        'Ravenscar profile',
        'Safety-critical Ada real-time tasking subset with pragma Profile(Ravenscar), protected objects, ceiling locking and FIFO tasks / CPython WASI',
        'en.wikipedia.org/wiki/Ravenscar_profile',
        [
            (
                'with Ada.Text_IO; use Ada.Text_IO;\n'
                'procedure Ceiling_Demo is\n'
                '   pragma Profile (Ravenscar);\n'
                '   Low_Prio  : constant Integer := 10;\n'
                '   High_Prio : constant Integer := 20;\n'
                '   protected type Sensor_Buffer is\n'
                '      pragma Priority (High_Prio);\n'
                '      procedure Write (Val : Integer);\n'
                '      procedure Read (Val : out Integer);\n'
                '   private\n'
                '      Data : Integer := 0;\n'
                '   end Sensor_Buffer;\n'
                '   protected body Sensor_Buffer is\n'
                '      procedure Write (Val : Integer) is\n'
                '      begin\n'
                '         Data := Val;\n'
                '      end Write;\n'
                '      procedure Read (Val : out Integer) is\n'
                '      begin\n'
                '         Val := Data;\n'
                '      end Read;\n'
                '   end Sensor_Buffer;\n'
                '   Buf : Sensor_Buffer;\n'
                '   task type T_Hi;\n'
                '   task body T_Hi is\n'
                '   begin\n'
                '      Buf.Write (42);\n'
                '      Put_Line ("HI");\n'
                '   end T_Hi;\n'
                '   task type T_Lo;\n'
                '   task body T_Lo is\n'
                '      V : Integer := 0;\n'
                '   begin\n'
                '      Buf.Read (V);\n'
                '      Put_Line ("LO=" & Integer\'Image (V));\n'
                '   end T_Lo;\n'
                '   Lo : T_Lo with Priority => Low_Prio;\n'
                '   Hi : T_Hi with Priority => High_Prio;\n'
                'begin\n'
                '   null;\n'
                'end Ceiling_Demo;\n',
                'HI\nLO= 42\n',
            ),
            (
                'procedure Sum_Loop is\n'
                '   pragma Profile (Ravenscar);\n'
                '   Acc : Integer := 0;\n'
                'begin\n'
                '   for I in 1 .. 5 loop\n'
                '      Acc := Acc + I;\n'
                '   end loop;\n'
                '   Put_Line ("SUM=" & Integer\'Image (Acc));\n'
                'end Sum_Loop;\n',
                'SUM= 15\n',
            ),
            (
                'procedure Branch_Test is\n'
                '   pragma Profile (Ravenscar);\n'
                '   X : Integer := 7;\n'
                'begin\n'
                '   if X > 5 then\n'
                '      Put_Line ("OK");\n'
                '   else\n'
                '      Put_Line ("NO");\n'
                '   end if;\n'
                'end Branch_Test;\n',
                'OK\n',
            ),
            (
                emit_ravenscar('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'procedure Bad_Ceiling is\n'
        '   pragma Profile (Ravenscar);\n'
        '   protected Obj is\n'
        '      pragma Priority (5);\n'
        '      procedure Ping;\n'
        '   end Obj;\n'
        '   protected body Obj is\n'
        '      procedure Ping is begin null; end Ping;\n'
        '   end Obj;\n'
        '   task type T;\n'
        '   task body T is begin Obj.Ping; end T;\n'
        '   Worker : T with Priority => 20;\n'
        'begin\n'
        '   null;\n'
        'end Bad_Ceiling;\n',
    ),
    'mic162002': (
        'Mic-1, Mic-2',
        'Tanenbaum Mic-1/Mic-2 Micro-Assembly Language (MAL) datapath microinstructions, ALU, rd/wr MMIO and conditional JAM branches / CPython WASI',
        'en.wikipedia.org/wiki/Mic-1',
        [
            (
                '// @reg SP=10\n'
                '// @mem 10=18, 11=24\n'
                'Main1: MAR = SP; rd;\n'
                '       SP = SP + 1;\n'
                '       H = MDR;\n'
                '       MAR = SP; rd;\n'
                '       MDR = MDR + H;\n'
                '       MAR = -2; wr;\n'
                '       halt;\n',
                '42\n',
            ),
            (
                'Init:  H = 5;\n'
                '       TOS = 0;\n'
                'Loop:  alu = H;\n'
                '       if (Z) goto Done; else goto Step;\n'
                'Step:  TOS = TOS + H;\n'
                '       H = H - 1;\n'
                '       goto Loop;\n'
                'Done:  MAR = -2; MDR = TOS; wr;\n'
                '       halt;\n',
                '15\n',
            ),
            (
                'Main:  MAR = -1; MDR = 77; wr;\n'
                '       MAR = -1; MDR = 49; wr;\n'
                '       MAR = -1; MDR = 10; wr;\n'
                '       halt;\n',
                'M1\n',
            ),
            (
                emit_mic1('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'Main: goto MissingLabel;\n',
    ),
    'optran62002': (
        'OPTRAN',
        'Saarbrücken Optimizing Program Transformation & Attribute Grammar language with t-unit, TREE GRAMMAR, ATTRIBUTES, SEMANTIC RULES, TRANSFORMATION RULES and STRATEGY / CPython WASI',
        'rw.cs.uni-saarland.de/projects/optran',
        [
            (
                't-unit ConstOpt;\n'
                'TREE GRAMMAR\n'
                '    Exp ::= Add(Exp, Exp) | Mul(Exp, Exp) | Int(Lit).\n'
                'ATTRIBUTES\n'
                '    Exp: [ val: Integer ];\n'
                'SEMANTIC RULES\n'
                '    Exp ::= Add(e1, e2):\n'
                '        Exp.val := e1.val + e2.val;\n'
                '    Exp ::= Mul(e1, e2):\n'
                '        Exp.val := e1.val * e2.val;\n'
                '    Exp ::= Int(x):\n'
                '        Exp.val := x.val;\n'
                'TRANSFORMATION RULES\n'
                '    rule ElimZero:\n'
                '        Add(Int(0), e:Exp) => e;\n'
                '    rule ElimOne:\n'
                '        Mul(Int(1), e:Exp) => e;\n'
                'STRATEGY\n'
                '    apply ElimZero, ElimOne bottom-up on Exp;\n'
                'EVAL root = Add(Int(0), Mul(Int(1), Add(Int(6), Int(8))));\n'
                'PRINT root;\n'
                'PRINT root.val;\n'
                'end\n',
                'Add(Int(6), Int(8))\n14\n',
            ),
            (
                't-unit Guarded;\n'
                'TREE GRAMMAR\n'
                '    Exp ::= Add(Exp, Exp) | Int(Lit).\n'
                'ATTRIBUTES\n'
                '    Exp: [ val: Integer ];\n'
                'SEMANTIC RULES\n'
                '    Exp ::= Add(e1, e2): Exp.val := e1.val + e2.val;\n'
                '    Exp ::= Int(x): Exp.val := x.val;\n'
                'TRANSFORMATION RULES\n'
                '    rule DropPos:\n'
                '        Add(e:Exp, Int(0)) => e when e.val > 0;\n'
                'STRATEGY\n'
                '    apply DropPos top-down on Exp;\n'
                'EVAL t = Add(Int(9), Int(0));\n'
                'PRINT t.val;\n'
                'end\n',
                '9\n',
            ),
            (
                't-unit Msg;\n'
                'TREE GRAMMAR\n'
                '    Out ::= Leaf(Str).\n'
                'PRINT "OPTRAN-OK\\n";\n'
                'end\n',
                'OPTRAN-OK\n',
            ),
            (
                emit_optran('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        't-unit Bad;\nEVAL x = Unknown(1);\nend\n',
    ),
    'pl862002': (
        'PL.8',
        'IBM Research PL.8 systems programming language with PROC OPTIONS(MAIN), DCL, DO..END, IF..THEN..ELSE, and PUT LIST/EDIT / CPython WASI',
        'en.wikipedia.org/wiki/PL/8',
        [
            (
                'FACT_MAIN: PROC OPTIONS(MAIN);\n'
                '  FACT: PROC (N) RETURNS(FIXED BIN(31));\n'
                '    DCL N FIXED BIN(31);\n'
                '    IF N <= 1 THEN RETURN(1);\n'
                '    RETURN(N * FACT(N - 1));\n'
                '  END FACT;\n'
                '  DCL RES FIXED BIN(31);\n'
                '  RES = FACT(5);\n'
                '  PUT SKIP LIST(\'FACT=\', RES);\n'
                'END FACT_MAIN;\n',
                'FACT= 120\n',
            ),
            (
                'LOOP_MAIN: PROC OPTIONS(MAIN);\n'
                '  DCL TOTAL FIXED BIN(31) INIT(0);\n'
                '  DCL I FIXED BIN(31);\n'
                '  DO I = 1 TO 10 BY 2;\n'
                '    TOTAL = TOTAL + I;\n'
                '  END;\n'
                '  IF TOTAL > 20 THEN DO;\n'
                '    PUT SKIP LIST(\'BIG\', TOTAL);\n'
                '  END; ELSE DO;\n'
                '    PUT SKIP LIST(\'SMALL\', TOTAL);\n'
                '  END;\n'
                'END LOOP_MAIN;\n',
                'BIG 25\n',
            ),
            (
                'ARR_MAIN: PROC OPTIONS(MAIN);\n'
                '  DCL A(4) FIXED BIN(31);\n'
                '  DCL K FIXED BIN(31) INIT(1);\n'
                '  DO WHILE(K <= 3);\n'
                '    A(K) = K * K;\n'
                '    K = K + 1;\n'
                '  END;\n'
                '  PUT EDIT(\'S=\', A(1)+A(2)+A(3), BYTE(10)) (A);\n'
                'END ARR_MAIN;\n',
                'S=14\n',
            ),
            (
                emit_pl8("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'BAD: PROC OPTIONS(MAIN);\n  DCL X FIXED BIN(31);\n  X = 1 / 0;\nEND BAD;\n',
    ),
    'sstar62002': (
        'S*A',
        'Dasgupta S*A microprogramming language with machine/reg declarations, cocycle..coend parallel atomic register transfers and assert / CPython WASI',
        'hopl.info/showlanguage.prx?exp=821',
        [
            (
                'machine SwapTest;\n'
                'reg A, B : bit(8);\n'
                'begin\n'
                '  A := 0x12;\n'
                '  B := 0x34;\n'
                '  cocycle\n'
                '    A := B;\n'
                '    B := A;\n'
                '  coend;\n'
                '  assert(A = 0x34);\n'
                '  assert(B = 0x12);\n'
                '  writeln(\'A=\', A, \',B=\', B);\n'
                'end.\n',
                'A=52,B=18\n',
            ),
            (
                'machine FibCycle;\n'
                'reg X, Y : bit(16);\n'
                'var i : int;\n'
                'begin\n'
                '  X := 0; Y := 1;\n'
                '  for i := 1 to 6 do\n'
                '    cocycle\n'
                '      X := Y;\n'
                '      Y := X + Y;\n'
                '    coend;\n'
                '  writeln(X);\n'
                'end.\n',
                '8\n',
            ),
            (
                'program Mask8;\n'
                'reg R : bit(8);\n'
                'begin\n'
                '  R := 255 + 5;\n'
                '  writeln(R);\n'
                'end.\n',
                '4\n',
            ),
            (
                emit_sstar("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'machine Conflict;\nreg R : bit(8);\nbegin\n  cocycle\n    R := 1;\n    R := 2;\n  coend;\nend.\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62002a.py', k], tests, ref)
