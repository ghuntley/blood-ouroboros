import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    t = Source(text)
    t.raw = raw
    t.k = k
    return t


def _esc_c(s):
    if not s:
        return ''
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_ibm1401sps(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        '00010        W  MSG\n'
        '00020        H\n'
        f'00030MSG     DCW "{_esc_c(a)}{D}{_esc_c(b)}"\n'
        '00040        END\n'
    )
    return _make_source(raw, code, 'ibm1401sps67001')


def emit_dapalgol(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        'BEGIN\n'
        f'  WRITE("{_esc_c(a)}{D}{_esc_c(b)}");\n'
        'END\n'
    )
    return _make_source(raw, code, 'dapalgol67001')


labels = {
    'ibm1401sps67001': ['IBM 1401 Symbolic Programming System', '1959 fixed-column IBM 1401 SPS punched-card assembler (DCW/MCW/A/S/C/B/W/H) / CPython WASI'],
    'dapalgol67001': ['DAP-Algol', '1985 ICL/AMT DAP SIMD 2D bit-serial array ALGOL (MATRIX, SHNP/SHEP, WHERE, ANY/ALL) / CPython WASI'],
}

wrap = {
    'ibm1401sps67001': emit_ibm1401sps,
    'dapalgol67001': emit_dapalgol,
}

bad = {
    'ibm1401sps67001': [
        '00010        BAD 123\n',
        '00010        W  MISSING\n00020        H\n',
    ],
    'dapalgol67001': [
        'BEGIN\n  INTEGER MATRIX A[2,2];\n  INTEGER MATRIX B[3,3];\n  A := A + B;\nEND\n',
        'BEGIN\n  WRITE(undefined_var);\nEND\n',
    ],
}

SPECS = {
    'ibm1401sps67001': (
        [
            (
                '00010LOOP    A  ONE        SUM\n'
                '00020        S  ONE        CNT\n'
                '00030        C  ZERO       CNT\n'
                '00040        B  LOOP                  /\n'
                '00050        W  SUM\n'
                '00060        H\n'
                '00070ONE     DCW 001\n'
                '00080ZERO    DCW 000\n'
                '00090CNT     DCW 005\n'
                '00100SUM     DCW 010\n'
                '00110        END\n',
                '015',
            ),
            (
                '00010        MCWSRC        DST\n'
                '00020        W  DST\n'
                '00030        H\n'
                '00040SRC     DCW "1401"\n'
                '00050DST     DS  4\n'
                '00060        END\n',
                '1401',
            ),
            (
                '* IBM 1401 SPS compare and conditional branch\n'
                '00010        C  LIM        VAL\n'
                '00020        B  HIGH                  U\n'
                '00030        W  LOWM\n'
                '00040        H\n'
                '00050HIGH    W  HIM\n'
                '00060        H\n'
                '00070LIM     DCW 05\n'
                '00080VAL     DCW 09\n'
                '00090LOWM    DCW "LO"\n'
                '00100HIM     DCW "HI"\n'
                '00110        END\n',
                'HI',
            ),
        ],
        'https://pldb.io/concepts/ibm-1401-symbolic-programming-system.html',
    ),
    'dapalgol67001': (
        [
            (
                'BEGIN\n'
                '  INTEGER MATRIX G[3, 3];\n'
                '  INTEGER MATRIX E[3, 3];\n'
                '  G := MAT_ROW(3, 3) + 1;\n'
                '  E := SHEP(G, 1);\n'
                '  WHERE E > 1 DO E := E * 2;\n'
                '  PRINT(SUM(E));\n'
                'END\n',
                '22\n',
            ),
            (
                'BEGIN\n'
                '  INTEGER MATRIX M[2, 3];\n'
                '  M := MAT_COL(2, 3);\n'
                '  IF ANY(M = 2) AND NOT ALL(M > 0) THEN\n'
                '    PRINTLN(MAXV(M))\n'
                '  ELSE\n'
                '    PRINTLN(0);\n'
                'END\n',
                '2\n',
            ),
            (
                'BEGIN\n'
                '  INTEGER PROCEDURE FACT(N);\n'
                '    IF N <= 1 THEN RETURN 1 ELSE RETURN N * FACT(N - 1);\n'
                '  WRITE("F=", FACT(5));\n'
                'END\n',
                'F=120',
            ),
        ],
        'https://pldb.io/concepts/dap-algol.html',
    ),
}


def register(reg):
    for k, (tests, ref) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp67001a.py', k], tests, ref)


def js_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'const a = ' + json.dumps(a_marker) + ';\n'
        'const d = "' + D + '";\n'
        'const b = ' + json.dumps(b_marker) + ';\n'
        'std.out.puts(a + d + b);\n'
    )


def py_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'import sys\n'
        'a = ' + repr(a_marker) + '\n'
        'd = "' + D + '"\n'
        'b = ' + repr(b_marker) + '\n'
        '_ = sys.stdout.write(a + d + b)\n'
    )
