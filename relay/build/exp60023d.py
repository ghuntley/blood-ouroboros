import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _lit(s):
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
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return '"' + ''.join(out) + '"'


def _chunks(s, step=65536):
    return [f'  WRITE({_lit(s[i:i + step])});' for i in range(0, len(s), step)]


def emit_booster(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _chunks(left) + [f'  WRITE("{D}");'] + _chunks(right)
    code = 'MODULE Relay;\nBEGIN\n' + '\n'.join(body) + '\nEND Relay;\n'
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"const d='{D}';std.out.puts("
        + json.dumps(t.replace(D, m))
        + f".split({json.dumps(m)}).join(d));"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"d='{D}';print("
        + json.dumps(t.replace(D, m))
        + f".replace({json.dumps(m)},d),end='')"
    )


labels = {
    'booster60023': [
        'Booster',
        'Data-parallel shapes, view calculus transformations and array loops / QuickJS',
    ]
}

wrap = {'booster60023': emit_booster}

bad = {'booster60023': 'MODULE Bad; SHAPE A (3) OF INTEGER; BEGIN WRITE(A[5]); END Bad;'}

TESTS = [
    (
        'MODULE T1;\n'
        'SHAPE A (5) OF INTEGER;\n'
        'VIEW V (5) OF INTEGER;\n'
        'INTEGER i;\n'
        'BEGIN\n'
        '  FROM i := 0 TO 4 DO A[i] := (i + 1) * 10; END;\n'
        '  V[i] <- A[4 - i];\n'
        '  V[0] := 99;\n'
        '  WRITE(A[4]); WRITE(" "); WRITE(V[1]);\n'
        'END T1;',
        '99 40',
    ),
    (
        'MODULE T2;\n'
        'SHAPE A (6) OF INTEGER;\n'
        'VIEW M {2#3} OF INTEGER;\n'
        'INTEGER i;\n'
        'BEGIN\n'
        '  FROM i := 0 TO 5 DO A[i] := i + 1; END;\n'
        '  M{2#3}[i, j] <- A[i * 3 + j];\n'
        '  WRITE(M[1, 2]);\n'
        'END T2;',
        '6',
    ),
    (
        'MODULE T3;\n'
        'SHAPE M (2#3) OF INTEGER;\n'
        'VIEW R (3) OF INTEGER;\n'
        'INTEGER i, j;\n'
        'BEGIN\n'
        '  FROM i := 0 TO 1 DO FROM j := 0 TO 2 DO M[i, j] := i * 10 + j; END; END;\n'
        '  R <- M[1, _];\n'
        '  WRITE(R[0] + R[1] + R[2]);\n'
        'END T3;',
        '33',
    ),
    (
        'MODULE T4;\n'
        'SHAPE A (4) OF INTEGER;\n'
        'INTEGER i, s;\n'
        'BEGIN\n'
        '  s := 0;\n'
        '  FROM i := 0 TO 3 DO A[i] := i * i; IF A[i] > 2 THEN s := s + A[i]; END; END;\n'
        '  WRITE(s);\n'
        'END T4;',
        '13',
    ),
]


def register(reg):
    reg(
        'booster60023',
        'qjs',
        ['--std', '--script', '/tools/exp60023d_booster60023.js'],
        TESTS,
        'pldb.io/concepts/booster.html',
    )
