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


def _acsl_emit_chunk(lbl, s):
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
    return f"  WRITE (6, {lbl}){args_str}\n  {lbl} FORMAT({','.join(fmt_items)})\n"


def emit_acsl(raw):
    left, right = raw.split(D)
    parts = ['PROGRAM EMIT\nINITIAL\n']
    lbl = 100
    for ch in _chunk(left):
        parts.append(_acsl_emit_chunk(lbl, ch))
        lbl += 1
    parts.append(f"  WRITE (6, {lbl})\n  {lbl} FORMAT('{D}',$)\n")
    lbl += 1
    for ch in _chunk(right):
        parts.append(_acsl_emit_chunk(lbl, ch))
        lbl += 1
    parts.append('END\nEND\n')
    return _make_source(raw, ''.join(parts), 'acsl60055')


def emit_aleo(raw):
    left, right = raw.split(D)
    parts = ['program emit.aleo;\nfunction main:\n']
    for ch in _chunk(left):
        parts.append('    output "' + _esc_dq(ch) + '" as string.public;\n')
    parts.append('    output "' + D + '" as string.public;\n')
    for ch in _chunk(right):
        parts.append('    output "' + _esc_dq(ch) + '" as string.public;\n')
    return _make_source(raw, ''.join(parts), 'aleo60055')


def _cb80_emit_chunk(s):
    items = []
    buf = []

    def flush_buf():
        if buf:
            items.append('"' + ''.join(buf) + '"')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            flush_buf()
            items.append(f'CHR$({o})')
        else:
            buf.append(ch)
    flush_buf()
    if not items:
        return ''
    return 'PRINT ' + ';'.join(items) + ';\n'


def emit_cb80(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(_cb80_emit_chunk(ch))
    parts.append(f'PRINT "{D}";\n')
    for ch in _chunk(right):
        parts.append(_cb80_emit_chunk(ch))
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'cb8060055')


def emit_bsharp(raw):
    left, right = raw.split(D)
    parts = ['component Emit {\n    static void Main() {\n']
    for ch in _chunk(left):
        parts.append('        Console.Write("' + _esc_dq(ch) + '");\n')
    parts.append('        Console.Write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('        Console.Write("' + _esc_dq(ch) + '");\n')
    parts.append('    }\n}\n')
    return _make_source(raw, ''.join(parts), 'bsharp60055')


def emit_aui(raw):
    left, right = raw.split(D)
    segs = []
    for ch in _chunk(left):
        segs.append('"' + _esc_dq(ch) + '"')
    segs.append('"' + D + '"')
    for ch in _chunk(right):
        segs.append('"' + _esc_dq(ch) + '"')
    return _make_source(raw, 'main = ' + ' ++ '.join(segs) + '\n', 'aui60055')


def emit_blueprints(raw):
    left, right = raw.split(D)
    if len(left) + len(right) <= 65536:
        chunks = [('raw', _esc_dq(left) + D + _esc_dq(right))]
    else:
        chunks = [('raw', _esc_dq(ch)) for ch in _chunk(left)] + [('raw', D)] + [('raw', _esc_dq(ch)) for ch in _chunk(right)]
    lines = []
    n_prints = len(chunks)
    ev_link = 'LinkedTo=(P0 0E),' if n_prints > 0 else ''
    lines.append(
        'Begin Object Class=/Script/BlueprintGraph.K2Node_Event Name="E0"\n'
        '   EventReference=(MemberParent=Class\'"/Script/Engine.Actor"\',MemberName="ReceiveBeginPlay")\n'
        f'   CustomProperties Pin (PinId=ET,PinName="then",Direction="EGPD_Output",PinType.PinCategory="exec",{ev_link})\n'
        'End Object\n'
    )
    for idx, (_, dv) in enumerate(chunks):
        node_name = f'P{idx}'
        prev_link = 'E0 ET' if idx == 0 else f'P{idx - 1} {idx - 1}T'
        next_link = f'LinkedTo=(P{idx + 1} {idx + 1}E),' if idx + 1 < n_prints else ''
        lines.append(
            f'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="{node_name}"\n'
            '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetSystemLibrary"\',MemberName="PrintString")\n'
            f'   CustomProperties Pin (PinId={idx}E,PinName="execute",Direction="EGPD_Input",PinType.PinCategory="exec",LinkedTo=({prev_link}),)\n'
            f'   CustomProperties Pin (PinId={idx}T,PinName="then",Direction="EGPD_Output",PinType.PinCategory="exec",{next_link})\n'
            f'   CustomProperties Pin (PinId={idx}S,PinName="InString",Direction="EGPD_Input",PinType.PinCategory="string",DefaultValue="{dv}",)\n'
            f'   CustomProperties Pin (PinId={idx}N,PinName="bNewLine",Direction="EGPD_Input",PinType.PinCategory="bool",DefaultValue="false",)\n'
            'End Object\n'
        )
    return _make_source(raw, ''.join(lines), 'blueprints60055')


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
    'acsl60055': emit_acsl,
    'aleo60055': emit_aleo,
    'cb8060055': emit_cb80,
    'bsharp60055': emit_bsharp,
    'aui60055': emit_aui,
    'blueprints60055': emit_blueprints,
}

SPECS = {
    'acsl60055': (
        'Advanced Continuous Simulation Language',
        'ACSL continuous ODE simulation, INITIAL/DYNAMIC/DERIVATIVE topological sorting, INTEG/LIMINT RK4 and WRITE/FORMAT / CPython WASI',
        'en.wikipedia.org/wiki/Advanced_Continuous_Simulation_Language',
        [
            (
                'PROGRAM Decay\n'
                '  INITIAL\n'
                '    CONSTANT K = 2.0\n'
                '    X0 = 1.0\n'
                '  END\n'
                '  DYNAMIC\n'
                '    CINTERVAL CINT = 0.5\n'
                '    NSTEPS NSTP = 10\n'
                '    TSTOP TST = 1.0\n'
                '    DERIVATIVE\n'
                '      X = INTEG(DX, X0)\n'
                '      DX = -K * X\n'
                '    END\n'
                '    DISCRETE\n'
                '      WRITE (6, 10) T, X\n'
                '      10 FORMAT(F4.2, 1X, F6.4)\n'
                '    END\n'
                '  END\n'
                'END\n',
                '0.00 1.0000\n0.50 0.3679\n1.00 0.1353\n',
            ),
            (
                'PROGRAM TopoSort\n'
                '  INITIAL\n'
                '    CONSTANT A = 3.0\n'
                '  END\n'
                '  DYNAMIC\n'
                '    CINTERVAL CINT = 1.0\n'
                '    TSTOP TST = 0.0\n'
                '    DERIVATIVE\n'
                '      Y = Z + 2.0\n'
                '      Z = A * 4.0\n'
                '    END\n'
                '  END\n'
                '  TERMINAL\n'
                '    WRITE (6, 20) Y, Z\n'
                '    20 FORMAT(\'Y=\', F4.1, \' Z=\', F4.1)\n'
                '  END\n'
                'END\n',
                'Y=14.0 Z=12.0\n',
            ),
            (
                'PROGRAM FreeFall\n'
                '  INITIAL\n'
                '    G = 10.0\n'
                '  END\n'
                '  DYNAMIC\n'
                '    CINTERVAL CINT = 0.25\n'
                '    NSTEPS NSTP = 2\n'
                '    TSTOP TST = 2.0\n'
                '    DERIVATIVE\n'
                '      V = INTEG(-G, 0.0)\n'
                '      Y = INTEG(V, 5.0)\n'
                '      TERMT(Y .LE. 0.0)\n'
                '    END\n'
                '  END\n'
                '  TERMINAL\n'
                '    IF (Y .LE. 0.0) WRITE (6, 30) T\n'
                '    30 FORMAT(\'HIT@\', F4.2)\n'
                '  END\n'
                'END\n',
                'HIT@1.00\n',
            ),
            (
                emit_acsl("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'PROGRAM LoopErr\nDYNAMIC\nDERIVATIVE\nA = B + 1.0\nB = A + 1.0\nEND\nEND\nEND\n',
    ),
    'aleo60055': (
        'Aleo',
        'Aleo Instructions register-based ZK VM IR with struct/record, typed arithmetic, branch.eq, cast and output / CPython WASI',
        'developer.aleo.org/aleo/language',
        [
            (
                'program arith.aleo;\n'
                '// @input r0 = 6u64, r1 = 7u64\n'
                'function mul_add:\n'
                '    input r0 as u64.private;\n'
                '    input r1 as u64.private;\n'
                '    mul r0 r1 into r2;\n'
                '    add r2 3u64 into r3;\n'
                '    output r3 as u64.public;\n',
                '45u64\n',
            ),
            (
                'program branch_test.aleo;\n'
                'record token:\n'
                '    owner as address.private;\n'
                '    amount as u64.private;\n'
                'function mint:\n'
                '    is.eq 5u64 5u64 into r0;\n'
                '    branch.eq r0 false to skip_add;\n'
                '    add 10u64 20u64 into r1;\n'
                '    branch.eq true true to done;\n'
                '    position skip_add;\n'
                '    cast 0u64 into r1 as u64;\n'
                '    position done;\n'
                '    cast aleo1qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq3ljyzc r1 into r2 as token.record;\n'
                '    output r2 as token.record;\n',
                '{ owner: aleo1qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq3ljyzc, amount: 30u64 }\n',
            ),
            (
                'program closure_test.aleo;\n'
                'closure sq:\n'
                '    input r0 as u32.private;\n'
                '    mul r0 r0 into r1;\n'
                '    output r1 as u32.private;\n'
                'function main:\n'
                '    call sq 9u32 into r0;\n'
                '    assert.eq r0 81u32;\n'
                '    output r0 as u32.public;\n',
                '81u32\n',
            ),
            (
                emit_aleo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'program bad.aleo;\nfunction main:\n    sub 1u8 2u8 into r0;\n    output r0 as u8.public;\n',
    ),
    'cb8060055': (
        'CB80',
        'Digital Research CB80 compiled CBASIC with 14-digit Decimal BCD, backslash continuation, multi-line DEF FN..FEND LOCAL and PRINT / CPython WASI',
        'rosettacode.org/wiki/Category:CB80',
        [
            (
                'REM 14-digit BCD Decimal precision & multi-line DEF FN\n'
                'DEF FN.FACT%(N%)\n'
                '  LOCAL RES%\n'
                '  IF N% <= 1 THEN \\\n'
                '    RES% = 1 \\\n'
                '  ELSE \\\n'
                '    RES% = N% * FN.FACT%(N% - 1)\n'
                '  ENDIF\n'
                '  FN.FACT% = RES%\n'
                'FEND\n'
                'TAX# = 0.1 + 0.2\n'
                'PRINT "FACT="; FN.FACT%(5); " BCD="; STR$(TAX#)\n',
                'FACT=120 BCD=0.3\n',
            ),
            (
                'SUM% = 0\n'
                'FOR I% = 1 TO 10 STEP 2\n'
                '  SUM% = SUM% + I%\n'
                'NEXT I%\n'
                'FOR J% = 10 TO 1\n'
                '  SUM% = SUM% + 999\n'
                'NEXT J%\n'
                'PRINT "SUM="; SUM%\n',
                'SUM=25\n',
            ),
            (
                'S$ = "CB80-BASIC"\n'
                'N% = 1\n'
                'WHILE N% <= 3\n'
                '  PRINT MID$(S$, N%, 1);\n'
                '  N% = N% + 1\n'
                'WEND\n'
                'PRINT "!"; LEFT$(S$, 4)\n',
                'CB8!CB80\n',
            ),
            (
                emit_cb80('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'FOR I% = 1 TO 5\nPRINT I%\n',
    ),
    'bsharp60055': (
        'B#',
        'Michel de Champlain B# embedded component language with ioreg8/16/32 MMIO registers, bit-slicing, interrupts and Console.Write / CPython WASI',
        'bsharplanguage.org',
        [
            (
                'component Driver {\n'
                '    const u8 MASK = 0x0F;\n'
                '    ioreg8 CtrlReg @ 0xFF00;\n'
                '    static void Main() {\n'
                '        CtrlReg = 0x25;\n'
                '        CtrlReg[7..4] = 0xA;\n'
                '        u8 low = CtrlReg[3..0] & MASK;\n'
                '        Console.WriteLine("REG=" + CtrlReg + ",LOW=" + low);\n'
                '    }\n'
                '}\n',
                'REG=165,LOW=5\n',
            ),
            (
                'component Timer {\n'
                '    u16 ticks = 0;\n'
                '    interrupt 0x08 void OnTick() {\n'
                '        ticks += 10;\n'
                '    }\n'
                '    static void Main() {\n'
                '        array R u8[4];\n'
                '        R[0] = 3;\n'
                '        R[1] = 7;\n'
                '        raise(0x08);\n'
                '        raise(0x08);\n'
                '        Console.WriteLine("T=" + ticks + ",R=" + (R[0] + R[1]));\n'
                '    }\n'
                '}\n',
                'T=20,R=10\n',
            ),
            (
                'component Counter {\n'
                '    u8 val = 1;\n'
                '    public u8 step(u8 d) {\n'
                '        val += d;\n'
                '        return val;\n'
                '    }\n'
                '    static void Main() {\n'
                '        Counter c = new Counter();\n'
                '        u8 sum = 0;\n'
                '        for (u8 i = 1; i <= 4; i++) {\n'
                '            sum = c.step(i);\n'
                '        }\n'
                '        Console.WriteLine(sum);\n'
                '    }\n'
                '}\n',
                '11\n',
            ),
            (
                emit_bsharp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'component Bad {\n    const u8 X = 1;\n    static void Main() {\n        X = 2;\n    }\n}\n',
    ),
    'aui60055': (
        'AUI',
        'Schneider & Cordy Abstract User Interface functional language with pattern matching, canvas, choose plasticity and where bindings / CPython WASI',
        'pldb.io/concepts/aui-lang.html',
        [
            (
                '-- @choice 1, 0\n'
                'draw (canvas <w, h> pins) = choose {\n'
                '    canvas <w, h> pins,\n'
                '    canvas <w, h> (pin : pins)\n'
                '} where\n'
                '    pin = <g, <30, 24>>;\n'
                '    g = choose { box <30, 20> (Fill Shaded), oval (Radius 15) (Fill Clear) }\n'
                'main = render (draw (canvas <100, 80> []))\n',
                'canvas <100, 80> [<box <30, 20> (Fill Shaded), <30, 24>>]\n',
            ),
            (
                'fact 0 = 1\n'
                'fact n = n * fact (n - 1)\n'
                'sumList [] = 0\n'
                'sumList (x:xs) = x + sumList xs\n'
                'main = fact 5 + sumList [1, 2, 3, 4]\n',
                '130\n',
            ),
            (
                'ui = canvas <300, 200> {\n'
                '    <box <35, 25> (Fill Shaded), <72, 66>>,\n'
                '    <label (Style Italic) "OK", <160, 50>>\n'
                '}\n'
                'main = render ui\n',
                'canvas <300, 200> {<box <35, 25> (Fill Shaded), <72, 66>>, <label (Style Italic) "OK", <160, 50>>}\n',
            ),
            (
                emit_aui('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'f 0 = 1\nmain = f 2\n',
    ),
    'blueprints60055': (
        'Blueprints',
        'Unreal Engine Blueprints visual scripting node-pin exec and dataflow graph text format (K2Node, Pin, LinkedTo) / CPython WASI',
        'pldb.io/concepts/blueprints.html',
        [
            (
                'Begin Object Class=/Script/BlueprintGraph.K2Node_Event Name="K2Node_Event_0"\n'
                '   EventReference=(MemberParent=Class\'"/Script/Engine.Actor"\',MemberName="ReceiveBeginPlay")\n'
                '   CustomProperties Pin (PinId=E1,PinName="then",Direction="EGPD_Output",PinType.PinCategory="exec",LinkedTo=(K2Node_CallFunction_2 P2E,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_0"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetMathLibrary"\',MemberName="Multiply_IntInt")\n'
                '   CustomProperties Pin (PinId=M0A,PinName="A",Direction="EGPD_Input",PinType.PinCategory="int",DefaultValue="6",)\n'
                '   CustomProperties Pin (PinId=M0B,PinName="B",Direction="EGPD_Input",PinType.PinCategory="int",DefaultValue="7",)\n'
                '   CustomProperties Pin (PinId=M0R,PinName="ReturnValue",Direction="EGPD_Output",PinType.PinCategory="int",LinkedTo=(K2Node_CallFunction_1 C1I,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_1"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetStringLibrary"\',MemberName="Conv_IntToString")\n'
                '   CustomProperties Pin (PinId=C1I,PinName="InInt",Direction="EGPD_Input",PinType.PinCategory="int",LinkedTo=(K2Node_CallFunction_0 M0R,))\n'
                '   CustomProperties Pin (PinId=C1R,PinName="ReturnValue",Direction="EGPD_Output",PinType.PinCategory="string",LinkedTo=(K2Node_CallFunction_2 P2S,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_2"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetSystemLibrary"\',MemberName="PrintString")\n'
                '   CustomProperties Pin (PinId=P2E,PinName="execute",Direction="EGPD_Input",PinType.PinCategory="exec",LinkedTo=(K2Node_Event_0 E1,))\n'
                '   CustomProperties Pin (PinId=P2S,PinName="InString",Direction="EGPD_Input",PinType.PinCategory="string",LinkedTo=(K2Node_CallFunction_1 C1R,))\n'
                'End Object\n',
                '42\n',
            ),
            (
                'Begin Object Class=/Script/BlueprintGraph.K2Node_Event Name="K2Node_Event_0"\n'
                '   EventReference=(MemberParent=Class\'"/Script/Engine.Actor"\',MemberName="ReceiveBeginPlay")\n'
                '   CustomProperties Pin (PinId=E1,PinName="then",Direction="EGPD_Output",PinType.PinCategory="exec",LinkedTo=(K2Node_IfThenElse_0 B_IN,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_CMP"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetMathLibrary"\',MemberName="Greater_IntInt")\n'
                '   CustomProperties Pin (PinId=CA,PinName="A",Direction="EGPD_Input",PinType.PinCategory="int",DefaultValue="10",)\n'
                '   CustomProperties Pin (PinId=CB,PinName="B",Direction="EGPD_Input",PinType.PinCategory="int",DefaultValue="3",)\n'
                '   CustomProperties Pin (PinId=CR,PinName="ReturnValue",Direction="EGPD_Output",PinType.PinCategory="bool",LinkedTo=(K2Node_IfThenElse_0 B_COND,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_IfThenElse Name="K2Node_IfThenElse_0"\n'
                '   CustomProperties Pin (PinId=B_IN,PinName="execute",Direction="EGPD_Input",PinType.PinCategory="exec",LinkedTo=(K2Node_Event_0 E1,))\n'
                '   CustomProperties Pin (PinId=B_COND,PinName="Condition",Direction="EGPD_Input",PinType.PinCategory="bool",LinkedTo=(K2Node_CallFunction_CMP CR,))\n'
                '   CustomProperties Pin (PinId=B_T,PinName="then",Direction="EGPD_Output",PinType.PinCategory="exec",LinkedTo=(K2Node_CallFunction_T PT_E,))\n'
                '   CustomProperties Pin (PinId=B_F,PinName="else",Direction="EGPD_Output",PinType.PinCategory="exec",LinkedTo=(K2Node_CallFunction_F PF_E,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_T"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetSystemLibrary"\',MemberName="PrintString")\n'
                '   CustomProperties Pin (PinId=PT_E,PinName="execute",Direction="EGPD_Input",PinType.PinCategory="exec",LinkedTo=(K2Node_IfThenElse_0 B_T,))\n'
                '   CustomProperties Pin (PinId=PT_S,PinName="InString",Direction="EGPD_Input",PinType.PinCategory="string",DefaultValue="GT",)\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_F"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetSystemLibrary"\',MemberName="PrintString")\n'
                '   CustomProperties Pin (PinId=PF_E,PinName="execute",Direction="EGPD_Input",PinType.PinCategory="exec",LinkedTo=(K2Node_IfThenElse_0 B_F,))\n'
                '   CustomProperties Pin (PinId=PF_S,PinName="InString",Direction="EGPD_Input",PinType.PinCategory="string",DefaultValue="LE",)\n'
                'End Object\n',
                'GT\n',
            ),
            (
                'Begin Object Class=/Script/BlueprintGraph.K2Node_Event Name="K2Node_Event_0"\n'
                '   EventReference=(MemberParent=Class\'"/Script/Engine.Actor"\',MemberName="ReceiveBeginPlay")\n'
                '   CustomProperties Pin (PinId=E1,PinName="then",Direction="EGPD_Output",PinType.PinCategory="exec",LinkedTo=(K2Node_ForLoop_0 FL_E,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_ForLoop Name="K2Node_ForLoop_0"\n'
                '   CustomProperties Pin (PinId=FL_E,PinName="execute",Direction="EGPD_Input",PinType.PinCategory="exec",LinkedTo=(K2Node_Event_0 E1,))\n'
                '   CustomProperties Pin (PinId=FL_F,PinName="FirstIndex",Direction="EGPD_Input",PinType.PinCategory="int",DefaultValue="1",)\n'
                '   CustomProperties Pin (PinId=FL_L,PinName="LastIndex",Direction="EGPD_Input",PinType.PinCategory="int",DefaultValue="3",)\n'
                '   CustomProperties Pin (PinId=FL_B,PinName="LoopBody",Direction="EGPD_Output",PinType.PinCategory="exec",LinkedTo=(K2Node_CallFunction_P PP_E,))\n'
                '   CustomProperties Pin (PinId=FL_I,PinName="Index",Direction="EGPD_Output",PinType.PinCategory="int",LinkedTo=(K2Node_CallFunction_C CI_I,))\n'
                '   CustomProperties Pin (PinId=FL_C,PinName="Completed",Direction="EGPD_Output",PinType.PinCategory="exec",LinkedTo=(K2Node_CallFunction_D PD_E,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_C"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetStringLibrary"\',MemberName="Conv_IntToString")\n'
                '   CustomProperties Pin (PinId=CI_I,PinName="InInt",Direction="EGPD_Input",PinType.PinCategory="int",LinkedTo=(K2Node_ForLoop_0 FL_I,))\n'
                '   CustomProperties Pin (PinId=CI_R,PinName="ReturnValue",Direction="EGPD_Output",PinType.PinCategory="string",LinkedTo=(K2Node_CallFunction_P PP_S,))\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_P"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetSystemLibrary"\',MemberName="PrintString")\n'
                '   CustomProperties Pin (PinId=PP_E,PinName="execute",Direction="EGPD_Input",PinType.PinCategory="exec",LinkedTo=(K2Node_ForLoop_0 FL_B,))\n'
                '   CustomProperties Pin (PinId=PP_S,PinName="InString",Direction="EGPD_Input",PinType.PinCategory="string",LinkedTo=(K2Node_CallFunction_C CI_R,))\n'
                '   CustomProperties Pin (PinId=PP_NL,PinName="bNewLine",Direction="EGPD_Input",PinType.PinCategory="bool",DefaultValue="false",)\n'
                'End Object\n'
                'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_D"\n'
                '   FunctionReference=(MemberParent=Class\'"/Script/Engine.KismetSystemLibrary"\',MemberName="PrintString")\n'
                '   CustomProperties Pin (PinId=PD_E,PinName="execute",Direction="EGPD_Input",PinType.PinCategory="exec",LinkedTo=(K2Node_ForLoop_0 FL_C,))\n'
                '   CustomProperties Pin (PinId=PD_S,PinName="InString",Direction="EGPD_Input",PinType.PinCategory="string",DefaultValue="!",)\n'
                'End Object\n',
                '123!\n',
            ),
            (
                emit_blueprints('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'Begin Object Class=/Script/BlueprintGraph.K2Node_CallFunction Name="K2Node_CallFunction_0"\n'
        '   CustomProperties Pin (PinId=P0,PinName="InString",Direction="EGPD_Input",LinkedTo=(MissingNode P99,))\n'
        'End Object\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60055a.py', k], tests, ref)
