import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make(code, raw):
    s = Source(code)
    s.raw = raw
    return s


def _split_char(text, ch, lit_fn, char_fn):
    parts = []
    for idx, chunk in enumerate(text.split(ch)):
        if idx > 0:
            parts.append(char_fn(ord(ch)))
        if chunk:
            parts.append(lit_fn(chunk))
    return parts


def wrap_sfc(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: "'" + s + "'"
    ch = lambda n: f'WRITE_CHAR({n})'
    items = _split_char(left, "'", lit, ch)
    items.append("'" + D + "'")
    items.extend(_split_char(right, "'", lit, ch))
    code = (
        'PROGRAM Emit\n'
        'INITIAL_STEP Start:\n'
        '  EmitOut(N);\n'
        'END_STEP\n'
        'ACTION EmitOut:\n'
        '  WRITE(' + ', '.join(items) + ');\n'
        'END_ACTION\n'
        'TRANSITION FROM Start TO Done := TRUE; END_TRANSITION\n'
        'STEP Done: END_STEP\n'
        'END_PROGRAM\n'
    )
    return _make(code, raw)


def wrap_wylbur(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: "'" + s + "'"
    ch = lambda n: f'.CHAR:{n}'
    items = _split_char(left, "'", lit, ch)
    items.append("'" + D + "'")
    items.extend(_split_char(right, "'", lit, ch))
    lines = []
    for i in range(0, len(items), 64):
        lines.append('TYPE ' + ', '.join(items[i:i + 64]))
    return _make('\n'.join(lines) + '\n', raw)


wrap = {
    'sfc63031': wrap_sfc,
    'wylbur63031': wrap_wylbur,
}


def py_wrap(t):
    assert t.count(D) == 1
    mark = '__EXP63031__'
    while mark in t:
        mark += '_'
    return 'print(' + json.dumps(t.replace(D, mark)) + '.replace(' + json.dumps(mark) + ', d), end="")\n'


def js_wrap(t):
    assert t.count(D) == 1
    mark = '__EXP63031__'
    while mark in t:
        mark += '_'
    return 'std.out.puts(' + json.dumps(t.replace(D, mark)) + '.split(' + json.dumps(mark) + ').join(d));\n'


labels = {
    'sfc63031': ['SFC', 'IEC 61131-3 Sequential Function Chart PLC language / QuickJS'],
    'wylbur63031': ['WYLBUR', 'Stanford/SLAC/NIH line-buffer, SNOBOL pattern & SuperWylbur macro language / QuickJS'],
}

refs = {
    'sfc63031': 'en.wikipedia.org/wiki/Sequential_function_chart',
    'wylbur63031': 'en.wikipedia.org/wiki/WYLBUR',
}

tests = {
    'sfc63031': [
        (
            'PROGRAM Counter\nVAR c : INT := 0; END_VAR\nINITIAL_STEP Init:\n  StepAct(N);\nEND_STEP\nACTION StepAct:\n  c := c + 1;\nEND_ACTION\nTRANSITION FROM Init TO Done := c >= 3; END_TRANSITION\nSTEP Done:\n  PrintRes(P1);\nEND_STEP\nACTION PrintRes:\n  WRITE(\'c=\', c);\nEND_ACTION\nEND_PROGRAM\n',
            'c=3',
        ),
        (
            'PROGRAM Parallel\nVAR a : INT := 0; b : INT := 0; END_VAR\nINITIAL_STEP Start: END_STEP\nTRANSITION FROM Start TO (BranchA, BranchB) := TRUE; END_TRANSITION\nSTEP BranchA: ActA(N); END_STEP\nSTEP BranchB: ActB(N); END_STEP\nACTION ActA: a := 10; END_ACTION\nACTION ActB: b := 32; END_ACTION\nTRANSITION FROM (BranchA, BranchB) TO Join := (a = 10) AND (b = 32); END_TRANSITION\nSTEP Join: Out(P1); END_STEP\nACTION Out: WRITE(a + b); END_ACTION\nEND_PROGRAM\n',
            '42',
        ),
        (
            'PROGRAM Stored\nVAR x : INT := 0; END_VAR\nINITIAL_STEP S0:\n  Latch(S);\nEND_STEP\nTRANSITION FROM S0 TO S1 := TRUE; END_TRANSITION\nSTEP S1: END_STEP\nTRANSITION FROM S1 TO S2 := x >= 2; END_TRANSITION\nSTEP S2:\n  Latch(R);\n  Show(P1);\nEND_STEP\nACTION Latch:\n  x := x + 1;\nEND_ACTION\nACTION Show:\n  IF x = 2 THEN WRITE(\'ok:\', x); ELSE WRITE(\'bad\'); END_IF;\nEND_ACTION\nEND_PROGRAM\n',
            'ok:2',
        ),
    ],
    'wylbur63031': [
        (
            "COLLECT 'id=(123)'\nCOLLECT 'id=(456)'\nCHANGE '(' DIGITS * 3 ')' TO 'NUM'\nLIST\n",
            'id=NUM\nid=NUM\n',
        ),
        (
            "SET S = 'wylbur'\nTYPE .UPPER:S, ':', .REVERSE:S, ':', .STRLEN:S\n",
            'WYLBUR:rublyw:6',
        ),
        (
            "SET I = 1\nSET SUM = 0\nWHILE I .LE 5 DO\n  IF (I .MOD 2) .EQ 1 THEN SET SUM = SUM + I\n  SET I = I + 1\nEND WHILE\nTYPE 'odd=', SUM\n",
            'odd=9',
        ),
    ],
}

bad = {
    'sfc63031': [
        'PROGRAM Bad\nSTEP S0: END_STEP\nEND_PROGRAM\n',
        'PROGRAM Bad\nINITIAL_STEP S0: MissingAct(N); END_STEP\nEND_PROGRAM\n',
        'PROGRAM Bad\nINITIAL_STEP S0: Act(N); END_STEP\nACTION Act: x := 1 / 0; END_ACTION\nEND_PROGRAM\n',
    ],
    'wylbur63031': [
        'TYPE MISSING_VAR\n',
        'SET X = 1 // 0\n',
        "IF 1 = 1 THEN\nTYPE 'unclosed'\n",
    ],
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', '/tools/exp63031a_' + k + '.js'], tests[k], refs[k])
