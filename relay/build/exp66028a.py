from __future__ import annotations

D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({'\\': '\\\\', '"': '\\"', '\n': '\\n', '\r': '\\r', '\t': '\\t'})


def _chunk(s: str, n: int = 65536):
    if not s:
        return []
    return [s[i:i + n] for i in range(0, len(s), n)]


def _make_source(raw: str, text: str, k: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_formula_algol(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'  WRITE("{c.translate(_ESC)}");' for c in _chunk(left)]
    parts.append(f'  WRITE("{D}");')
    parts.extend(f'  WRITE("{c.translate(_ESC)}");' for c in _chunk(right))
    return _make_source(raw, 'BEGIN\n' + '\n'.join(parts) + '\nEND\n', 'formulaalgol66028')


wrap = {
    'formulaalgol66028': emit_formula_algol,
}

labels = {
    'formulaalgol66028': [
        'Formula ALGOL',
        '1964 Perlis-Iturriaga CMU ALGOL extension for symbolic lists, description lists, pattern matching, EVAL/SUBS, and Markov schemes / CPython WASI',
    ],
}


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
    return f"std.out.puts({expr});\n"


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
    return f"print(({expr}), end='')\n"


bad = {
    'formulaalgol66028': [
        'BEGIN X <- (1 + ; END',
        'BEGIN PRINT(UNDEFINED_SYM); END',
    ],
}

_FA_EVAL = """\
COMMENT Formula symbolic construction, SUBS, and EVAL;
BEGIN
    FORM F, S1, S2;
    INTEGER Z;
    F <- (.X + .Y) ^ 2;
    S1 <- SUBS (.X, .Y) F (.A, 0);
    Z <- EVAL (.X, .Y) F (3, 4);
    PRINT(S1, Z);
END
"""

_FA_MARKOV = """\
BEGIN
    FORM F, R;
    SYMBOL S;
    F <- .P * (.Q + .R);
    S <- [[ .A:ANY * (.B:ANY + .C:ANY) -> .A * .B + .A * .C ]];
    R <- F .| S;
    PRINT(R);
END
"""

_FA_LISTS = """\
BEGIN
    SYMBOL L, ITM;
    INTEGER I, SUM;
    L <- [.ALPHA, 10, .BETA, 20];
    ALTER 3RD OF L TO 30;
    INSERT 40 AFTER LAST OF L;
    DELETE 1ST OF L;
    SUM <- 0;
    FOR ITM <- ELEMENTS OF L DO
        SUM <- SUM + ITM;
    PRINT(SUM, L);
END
"""

_FA_DLIST = """\
BEGIN
    SYMBOL FRUIT, PAT, EXTRACTED;
    BOOLEAN OK;
    FRUIT <-./ [.COLOR : .RED] [.SHAPE : .ROUND];
    PAT <- [.ALPHA, 7, 14, .OMEGA];
    OK <- PAT == [.ALPHA, X:INTEGER, Y:INTEGER, .OMEGA];
    PRINT(THE .COLOR OF FRUIT, OK, X + Y);
END
"""


def register(reg) -> None:
    sample_raw = 'a"b\\c\nd\t__INSERT_TABLE__'
    sample_out = 'a"b\\c\nd\tZ'

    reg(
        'formulaalgol66028',
        'python',
        ['-B', '/tools/exp66028a.py', 'formulaalgol66028'],
        [
            (_FA_EVAL, '(A + 0) ^ 2 49\n'),
            (_FA_MARKOV, 'P * Q + P * R\n'),
            (_FA_LISTS, '100 [10, 30, 20, 40]\n'),
            (_FA_DLIST, 'RED TRUE 21\n'),
            (emit_formula_algol(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://archive.org/details/bitsavers_cmuformulaapidDescriptionNov67_651214',
    )
