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


def emit_cold(raw):
    left, right = raw.split(D)
    parts = [f'"{_esc_dq(ch)}"' for ch in _chunk(left)]
    parts.append(f'"{D}"')
    parts.extend(f'"{_esc_dq(ch)}"' for ch in _chunk(right))
    return _make_source(raw, f"WRITE({', '.join(parts)});\n", 'cold61008')


def emit_ct(raw):
    left, right = raw.split(D)
    lines = ['unit main\n']
    for ch in _chunk(left):
        lines.append(f'  write "{_esc_dq(ch)}"\n')
    lines.append(f'  write "{D}"\n')
    for ch in _chunk(right):
        lines.append(f'  write "{_esc_dq(ch)}"\n')
    return _make_source(raw, ''.join(lines), 'ct61008')


def emit_dasl(raw):
    left, right = raw.split(D)
    parts = ['{\n']
    for ch in _chunk(left):
        parts.append(f'  WRITE("{_esc_dq(ch)}");\n')
    parts.append(f'  WRITE("{D}");\n')
    for ch in _chunk(right):
        parts.append(f'  WRITE("{_esc_dq(ch)}");\n')
    parts.append('};\n')
    return _make_source(raw, ''.join(parts), 'dasl61008')


def emit_devil(raw):
    left, right = raw.split(D)
    parts = ['driver {\n']
    for ch in _chunk(left):
        parts.append(f'  OUT("{_esc_dq(ch)}");\n')
    parts.append(f'  OUT("{D}");\n')
    for ch in _chunk(right):
        parts.append(f'  OUT("{_esc_dq(ch)}");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'devil61008')


def emit_explor(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'CALL WRITE("{_esc_dq(ch)}")\n')
    parts.append(f'CALL WRITE("{D}")\n')
    for ch in _chunk(right):
        parts.append(f'CALL WRITE("{_esc_dq(ch)}")\n')
    parts.append('STOP\n')
    return _make_source(raw, ''.join(parts), 'explor61008')


def emit_gasp2(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'      WRITE(*, \'RAW\') "{_esc_dq(ch)}"\n')
    parts.append(f'      WRITE(*, \'RAW\') "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'      WRITE(*, \'RAW\') "{_esc_dq(ch)}"\n')
    parts.append('      STOP\n')
    return _make_source(raw, ''.join(parts), 'gasp261008')


def emit_glypnir(raw):
    left, right = raw.split(D)
    parts = ['BEGIN\n']
    for ch in _chunk(left):
        parts.append(f'  WRITE("{_esc_dq(ch)}");\n')
    parts.append(f'  WRITE("{D}");\n')
    for ch in _chunk(right):
        parts.append(f'  WRITE("{_esc_dq(ch)}");\n')
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'glypnir61008')


def emit_ibm1620(raw):
    left, right = raw.split(D)
    insns = ['      ORG 100\n']
    data = []
    idx = 0
    for ch in _chunk(left):
        lbl = f'S{idx}'
        idx += 1
        insns.append(f'      WA {lbl}\n')
        data.append(f'{lbl}    DAS "{_esc_dq(ch)}"\n')
    lbl_d = f'S{idx}'
    idx += 1
    insns.append(f'      WA {lbl_d}\n')
    data.append(f'{lbl_d}    DAS "{D}"\n')
    for ch in _chunk(right):
        lbl = f'S{idx}'
        idx += 1
        insns.append(f'      WA {lbl}\n')
        data.append(f'{lbl}    DAS "{_esc_dq(ch)}"\n')
    insns.append('      H\n')
    return _make_source(raw, ''.join(insns + data), 'ibm1620sps61008')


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
    'cold61008': emit_cold,
    'ct61008': emit_ct,
    'dasl61008': emit_dasl,
    'devil61008': emit_devil,
    'explor61008': emit_explor,
    'gasp261008': emit_gasp2,
    'glypnir61008': emit_glypnir,
    'ibm1620sps61008': emit_ibm1620,
}

SPECS = {
    'cold61008': (
        'COLD',
        'Philips Research formal specification language COLD-1/COLD-K with SORT, FUNC, AXIOM rewriting and FORALL checks / CPython WASI',
        'pldb.io/concepts/cold.html',
        [
            (
                'CLASS TOGGLE IS\n'
                '  SORT State\n'
                '  FUNC on : -> State\n'
                '  FUNC off : -> State\n'
                '  FUNC toggle : State -> State\n'
                '  AXIOM\n'
                '    toggle(on) = off;\n'
                '    toggle(off) = on;\n'
                '  CHECK FORALL x:State (toggle(toggle(x)) = x);\n'
                '  EVAL toggle(toggle(on));\n'
                'END\n',
                'VALID\non\n',
            ),
            (
                'CLASS NAT IS\n'
                '  SORT Nat\n'
                '  FUNC z : -> Nat\n'
                '  FUNC s : Nat -> Nat\n'
                '  FUNC add : Nat # Nat -> Nat\n'
                '  AXIOM\n'
                '    FORALL y:Nat (add(z, y) = y);\n'
                '    FORALL x:Nat (FORALL y:Nat (add(s(x), y) = s(add(x, y))));\n'
                '  EVAL add(s(s(z)), s(z));\n'
                'END\n',
                's(s(s(z)))\n',
            ),
            (
                'CLASS BOOL_SPEC IS\n'
                '  SORT Bool\n'
                '  FUNC tt : -> Bool\n'
                '  FUNC ff : -> Bool\n'
                '  FUNC neg : Bool -> Bool\n'
                '  AXIOM\n'
                '    neg(tt) = ff;\n'
                '    neg(ff) = tt;\n'
                '  CHECK FORALL b:Bool (neg(b)!);\n'
                'END\n',
                'VALID\n',
            ),
            (
                emit_cold('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'CLASS PARTIAL IS\n'
            '  SORT S\n'
            '  FUNC a : -> S\n'
            '  FUNC b : -> S\n'
            '  FUNC f : S -> S\n'
            '  AXIOM f(a) = b;\n'
            '  CHECK FORALL x:S (f(x)!);\n'
            'END\n',
            'CLASS BAD IS FUNC f : UnknownSort -> UnknownSort END\n',
        ],
    ),
    'ct61008': (
        'cT',
        'Carnegie Mellon Sherwood cT language with unit, calc, loop/outloop/endloop, if/elseif/else and write / CPython WASI',
        'pldb.io/concepts/ct.html',
        [
            (
                'unit main\n'
                '  do factorial(5; res)\n'
                '  writeln res\n'
                'unit factorial(x; product)\n'
                '  define x, product\n'
                '  calc product := x\n'
                '  loop x > 1\n'
                '    calc x := x - 1\n'
                '    calc product := product * x\n'
                '  endloop\n',
                '120\n',
            ),
            (
                'unit main\n'
                '  calc n := 1\n'
                '  calc s := 0\n'
                '  loop\n'
                '    outloop n > 5\n'
                '    if n = 3\n'
                '      calc s := s + 10\n'
                '    elseif n > 3\n'
                '      calc s := s + n\n'
                '    else\n'
                '      calc s := s + 1\n'
                '    endif\n'
                '    calc n := n + 1\n'
                '  endloop\n'
                '  writeln "S=", s\n',
                'S=21\n',
            ),
            (
                'unit main\n'
                '  at 10, 20\n'
                '  calc a := 2 ^ 5\n'
                '  writeln a + 10\n',
                '42\n',
            ),
            (
                emit_ct('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'unit main\n  loop\n    calc x := 1\n',
            'unit main\n  writeln missing_var\n',
        ],
    ),
    'dasl61008': (
        "Datapoint's Advanced Systems Language",
        "Datapoint's Advanced Systems Language (DASL) with :=, {} blocks, PROC/FUNC, arrays and D$WRITE / CPython WASI",
        'pldb.io/concepts/datapoint-dasl.html',
        [
            (
                '{\n'
                '  X := OFFSET(5);\n'
                '  NUMVAR := (X + 2);\n'
                '  D$WRITE(SCREEN, NUMVAR);\n'
                '};\n',
                '12\n',
            ),
            (
                'FUNC FACT(N) {\n'
                '  IF N <= 1 THEN RETURN 1;\n'
                '  RETURN N * FACT(N - 1);\n'
                '};\n'
                '{\n'
                '  D$WRITE(SCREEN, "F=", FACT(6));\n'
                '};\n',
                'F=720\n',
            ),
            (
                '{\n'
                '  ARRAY A[4];\n'
                '  SUM := 0;\n'
                '  FOR I := 0 TO 3 DO {\n'
                '    A[I] := (I + 1) * 10;\n'
                '    SUM := SUM + A[I];\n'
                '  };\n'
                '  D$WRITE(SCREEN, SUM);\n'
                '};\n',
                '100\n',
            ),
            (
                emit_dasl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '{ ARRAY A[2]; A[5] := 1; };\n',
            '{ D$WRITE(SCREEN, UNDEF); };\n',
        ],
    ),
    'devil61008': (
        'DEVIL',
        'INRIA OSDI 2000 Device Interface Language with ports, masked registers, bit-slicing, concatenation # and pre-conditions / CPython WASI',
        'usenix.org/legacy/events/osdi2000/full_papers/merillon/merillon.pdf',
        [
            (
                'device busmouse (base : bit[8] port @ {0..3}) {\n'
                '  register cr = base @ 3, mask \'1001000.\' : bit[8];\n'
                '  variable config = cr[0] : { CONFIGURATION => \'1\', DEFAULT_MODE => \'0\' };\n'
                '  register index_reg = read base @ 2 : bit[8];\n'
                '  private variable index = index_reg[6..5] : int(2);\n'
                '  register x_low = read base @ 0, pre {index = 1} : bit[8];\n'
                '  register x_high = read base @ 1, pre {index = 1} : bit[8];\n'
                '  variable dx = x_high[3..0] # x_low[3..0] : signed int(8);\n'
                '}\n'
                'driver {\n'
                '  PORT[3] := 0x91;\n'
                '  SET config := 1;\n'
                '  PORT[2] := 0x20;\n'
                '  PORT[0] := 0x0f;\n'
                '  PORT[1] := 0x0f;\n'
                '  PRINT(config, ":", dx);\n'
                '}\n',
                'CONFIGURATION:-1\n',
            ),
            (
                'device uart (io : bit[8] port @ {0..1}) {\n'
                '  register status = read io @ 0 : bit[8];\n'
                '  variable ready = status[7] : { READY => \'1\', BUSY => \'0\' };\n'
                '  variable code = status[3..0] : int(4);\n'
                '}\n'
                'driver {\n'
                '  PORT[0] := 0x85;\n'
                '  PRINT(ready, ",", code);\n'
                '}\n',
                'READY,5\n',
            ),
            (
                'device timer (p : bit[8] port @ {0..1}) {\n'
                '  register ctrl = write p @ 0, mask \'11......\' : bit[8];\n'
                '  variable mode = ctrl[1..0] : int(2);\n'
                '}\n'
                'driver {\n'
                '  PORT[0] := 0xc0;\n'
                '  SET mode := 3;\n'
                '  OUT("OK");\n'
                '}\n',
                'OK',
            ),
            (
                emit_devil('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'device d (p : bit[8] port @ {0..1}) {\n'
            '  register r = write p @ 0, mask \'10101010\' : bit[8];\n'
            '  variable v = r[7..0] : int(8);\n'
            '}\n'
            'driver { SET v := 0x00; }\n',
            'device d (p : bit[8] port @ {0..1}) {\n'
            '  register idxr = read p @ 0 : bit[8];\n'
            '  variable idx = idxr[0] : int(1);\n'
            '  register data = read p @ 1, pre {idx = 1} : bit[8];\n'
            '  variable val = data[7..0] : int(8);\n'
            '}\n'
            'driver { PORT[0] := 0; PRINT(val); }\n',
        ],
    ),
    'explor61008': (
        'EXPLOR',
        'Ken Knowlton Bell Labs EXPLOR/MINI-EXPLOR 2D raster grid, PUT/PUT4, CHANJ, LOCOP cellular automata and SHOW / CPython WASI',
        'pldb.io/concepts/explor.html',
        [
            (
                'GRID 6, 3\n'
                'CALL PUT(0, 0, 1)\n'
                'CALL PUT4(1, 0, 1230)\n'
                'CALL PUT(5, 0, 3)\n'
                'CALL CHANJ(0, 0, 6, 1, 100, 3210)\n'
                'CALL SHOW(0, 0, 6, 1)\n'
                'STOP\n',
                'xx. X \n',
            ),
            (
                'GRID 5, 5\n'
                'CALL PUT(2, 2, 1)\n'
                'CALL LOCOP(0, 0, 5, 5, 100, 1, "HV", 1, 3123)\n'
                'CALL SHOW(1, 1, 3, 3)\n'
                'STOP\n',
                ' X \nX.X\n X \n',
            ),
            (
                'GRID 4, 2\n'
                'DO I = 0, 3\n'
                '  CALL PUT(I, 0, I)\n'
                'ENDDO\n'
                'CALL SHOW(0, 0, 4, 1)\n'
                'STOP\n',
                ' .xX\n',
            ),
            (
                emit_explor('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'GRID 4, 4\nCALL PUT(0, 0, 1)\nCALL CHANJ(0, 0, 4, 4, 100, 9999)\n',
            'GRID 4, 4\nCALL UNKNOWN(1)\n',
        ],
    ),
    'gasp261008': (
        'GASP II',
        'Pritsker & Kiviat GASP II discrete-event simulation with EVNT, COMMON, FILE/RGET event calendar and COLCT/GASPR / CPython WASI',
        'pldb.io/concepts/gasp-ii.html',
        [
            (
                '      COMMON/GCOM1/ATRIB(10),MSTOP,TNOW\n'
                '      ATRIB(1) = 1.0\n'
                '      ATRIB(2) = 1\n'
                '      ATRIB(3) = 10.0\n'
                '      CALL FILE(1)\n'
                '      CALL GASP\n'
                '      CALL GASPR\n'
                '      STOP\n'
                '      END\n'
                '      SUBROUTINE EVNT(M)\n'
                '      GO TO (10, 20), M\n'
                '   10 CALL COLCT(ATRIB(3), 1)\n'
                '      ATRIB(1) = TNOW + 2.5\n'
                '      ATRIB(2) = 2\n'
                '      ATRIB(3) = 20.0\n'
                '      CALL FILE(1)\n'
                '      RETURN\n'
                '   20 CALL COLCT(ATRIB(3), 1)\n'
                '      MSTOP = 1\n'
                '      RETURN\n'
                '      END\n',
                'COLCT 1: N=2 MEAN=15 MIN=10 MAX=20\n',
            ),
            (
                '      ATRIB(1) = 2.0\n'
                '      ATRIB(2) = 1\n'
                '      CALL FILE(1)\n'
                '      ATRIB(1) = 5.0\n'
                '      ATRIB(2) = 2\n'
                '      CALL FILE(1)\n'
                '      CALL GASP\n'
                '      STOP\n'
                '      END\n'
                '      SUBROUTINE EVNT(M)\n'
                '      GO TO (10, 20), M\n'
                '   10 ATRIB(1) = 99\n'
                '      CALL FILE(2)\n'
                '      RETURN\n'
                '   20 CALL RGET(2, IRTN)\n'
                '      PRINT *, TNOW, ATRIB(1)\n'
                '      RETURN\n'
                '      END\n',
                '5 99\n',
            ),
            (
                '      CALL COLCT(4.0, 2)\n'
                '      CALL COLCT(8.0, 2)\n'
                '      CALL COLCT(6.0, 2)\n'
                '      CALL GASPR\n'
                '      STOP\n',
                'COLCT 2: N=3 MEAN=6 MIN=4 MAX=8\n',
            ),
            (
                emit_gasp2('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '      ATRIB(1) = 1.0\n      CALL FILE(1)\n      CALL GASP\n',
            '      PRINT *, UNDEFINED_VAR\n',
        ],
    ),
    'glypnir61008': (
        'Glypnir',
        'Duncan Lawrie ILLIAC IV SIMD ALGOL extension with CU scalars, 64-lane PE vectors, PEN, ROUT, GET/PUT and FOR ALL / CPython WASI',
        'en.wikipedia.org/wiki/Glypnir',
        [
            (
                'BEGIN\n'
                '  PE INTEGER a, b, c;\n'
                '  CU INTEGER i, sum;\n'
                '  FOR ALL DO BEGIN\n'
                '    a := PEN;\n'
                '    b := ROUT(PEN, 1);\n'
                '    c := a + b;\n'
                '  END;\n'
                '  sum := 0;\n'
                '  FOR i := 0 STEP 1 UNTIL 3 DO\n'
                '    sum := sum + GET(c, i);\n'
                '  WRITELN(sum, ":", GET(c, 63));\n'
                'END\n',
                '16:63\n',
            ),
            (
                'BEGIN\n'
                '  PE INTEGER v;\n'
                '  FOR ALL PEN < 4 DO v := 10;\n'
                '  FOR ALL PEN >= 4 DO v := 1;\n'
                '  WRITELN(GET(v, 2), ",", GET(v, 10));\n'
                'END\n',
                '10,1\n',
            ),
            (
                'BEGIN\n'
                '  PE INTEGER x;\n'
                '  PUT(x, 5, 21);\n'
                '  FOR ALL DO x := x * 2;\n'
                '  WRITELN(GET(x, 5));\n'
                'END\n',
                '42\n',
            ),
            (
                emit_glypnir('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'BEGIN\n  CU INTEGER s;\n  s := PEN;\nEND\n',
            'BEGIN\n  PE INTEGER v;\n  WRITELN(GET(v, 64));\nEND\n',
        ],
    ),
    'ibm1620sps61008': (
        'IBM 1620',
        'IBM 1620 Symbolic Programming System (SPS) decimal variable-word-length assembler with TF, TD, A/S/M, C/BE/BH and WN/WA / CPython WASI',
        'pldb.io/concepts/1620sps.html',
        [
            (
                '      ORG 100\n'
                '      TF RES,A\n'
                '      A RES,B\n'
                '      WN RES\n'
                '      H\n'
                'A     DC 4,0017\n'
                'B     DC 4,0025\n'
                'RES   DS 4\n',
                '42',
            ),
            (
                '      ORG 100\n'
                'LOOP  A SUM,CNT\n'
                '      SM CNT,1\n'
                '      CM CNT,0\n'
                '      BH LOOP\n'
                '      WN SUM\n'
                '      H\n'
                'CNT   DC 2,5\n'
                'SUM   DC 4,0\n',
                '15',
            ),
            (
                '      ORG 100\n'
                '      M X,Y\n'
                '      WN X\n'
                '      WA NL\n'
                '      H\n'
                'X     DC 4,6\n'
                'Y     DC 4,7\n'
                'NL    DAS "\\n"\n',
                '42\n',
            ),
            (
                emit_ibm1620('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '      ORG 100\n      B MISSING\n      H\n',
            '      ORG 100\n      BADOP 1,2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61008a.py', k], tests, ref)
