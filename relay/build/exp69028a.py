from __future__ import annotations

D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({'\\': '\\\\', "'": "\\'", '\n': '\\n', '\r': '\\r', '\t': '\\t'})
_LIS_SQ = {"'": "''"}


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


def emit_meta2(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f"  .OUT('{c.translate(_ESC)}' *-)" for c in _chunk(left)]
    parts.append(f"  .OUT('{D}' *-)")
    parts.extend(f"  .OUT('{c.translate(_ESC)}' *-)" for c in _chunk(right))
    return _make_source(raw, '.SYNTAX MAIN\nMAIN = .EMPTY\n' + '\n'.join(parts) + '\n  ;\n.END\n', 'meta269028')


def _lis_quote(s: str) -> str:
    # LIS strings are single-line `'...'` with `''` escaping `'`
    chunks: list[str] = []
    cur: list[str] = []
    for ch in s:
        if ch == '\n':
            if cur:
                chunks.append("'" + ''.join(cur) + "'")
                cur = []
            chunks.append('LINE')
        elif ch == '\t':
            cur.append('\t')
        elif ch == "'":
            cur.append("''")
        else:
            cur.append(ch)
    if cur:
        chunks.append("'" + ''.join(cur) + "'")
    return 'OUT ' + ', '.join(chunks) + ';' if chunks else 'NULL;'


def emit_lis(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('  ' + _lis_quote(c))
    parts.append(f"  OUT '{D}';")
    for c in _chunk(right):
        parts.append('  ' + _lis_quote(c))
    return _make_source(raw, 'PROGRAM TABLEEMIT;\nBEGIN\n' + '\n'.join(parts) + '\nEND;\n', 'lis69028')


wrap = {
    'meta269028': emit_meta2,
    'lis69028': emit_lis,
}

labels = {
    'meta269028': [
        'Meta-II',
        '1964 Val Schorre syntax-oriented compiler-compiler (.SYNTAX, rules, /, $, .ID/.NUMBER/.EMPTY, .OUT/*1/*2, .LABEL, .END) / CPython WASI',
    ],
    'lis69028': [
        'Langage Implementation Systeme',
        '1974-1976 Jean Ichbiah CII system implementation language (PLEX, SET, ARRAY, PROCEDURE, => init, CASE/LOOP/EXIT, OUT..LINE) / CPython WASI',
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
    'meta269028': [
        '.SYNTAX BROKEN\nBROKEN = UNDEFINED_RULE ;\n.END\n',
        '.SYNTAX EXPR\nEXPR = .NUMBER ;\n.END\nnot_a_number',
    ],
    'lis69028': [
        'PROGRAM BAD; BEGIN X := ; END;',
        'PROGRAM BAD2; BEGIN OUT UNKNOWN_VAR, LINE; END;',
    ],
}

_META2_EXPR = """\
.SYNTAX EXPR
EXPR = TERM $( '+' TERM .OUT('ADD') / '-' TERM .OUT('SUB') ) ;
TERM = FACTOR $( '*' FACTOR .OUT('MUL') ) ;
FACTOR = .ID .OUT('LD ' *) / .NUMBER .OUT('LDI ' *) / '(' EXPR ')' ;
.END
x + 3 * y - 2
"""

_META2_LABELS = """\
.SYNTAX STMT
STMT = 'if' COND 'then' STMT .LABEL *1 .OUT('BRZ ' *1) / 'skip' .OUT('NOP') ;
COND = .ID .OUT('TST ' *) ;
.END
if flag then skip
"""

_META2_STRLIST = """\
.SYNTAX LIST
LIST = '[' ELEM $( ',' ELEM ) ']' ;
ELEM = .STRING .OUT('STR ' *) / .EMPTY ;
.END
['alpha','beta','gamma']
"""

_LIS_PLEX_LOOP = """\
PROGRAM DEMO;
  TYPE POINT = PLEX X, Y : INTEGER; END;
  P : POINT;
  I, ACC : INTEGER => 0;
BEGIN
  P.X := 3;
  P.Y := #10;
  FOR I := 1 TO 5 LOOP
    ACC := ACC + I;
  REPEAT;
  OUT 'P=', P.X + P.Y, ',ACC=', ACC, LINE;
END;
"""

_LIS_SET_CASE = """\
PROGRAM SETS;
  TYPE DAY = (MON, TUE, WED, THU, FRI);
  WORK : SET OF DAY => SET(MON | WED | FRI);
  D : DAY => WED;
BEGIN
  CASE D OF
    MON : OUT 'start', LINE;
    WED : IF D IN WORK THEN OUT 'midwork', LINE; ELSE OUT 'off', LINE; END;
    OTHERS : OUT 'other', LINE;
  END;
END;
"""

_LIS_PROC_EXIT = """\
PROGRAM PROCS;
  PROCEDURE SUM_TO(N : IN INTEGER; RES : OUT INTEGER);
    K, T : INTEGER => 0;
  BEGIN
    LOOP
      K := K + 1;
      T := T + K;
      EXIT IF K >= N;
    REPEAT;
    RES := T;
  END;
  ANS : INTEGER => 0;
BEGIN
  SUM_TO(N := 6, RES =: ANS);
  OUT 'ans=', ANS, LINE;
END;
"""


def register(reg) -> None:
    sample_raw = 'a"b\\c\nd\t__INSERT_TABLE__'
    sample_out = 'a"b\\c\nd\tZ'

    reg(
        'meta269028',
        'python',
        ['-B', '/tools/exp69028a.py', 'meta269028'],
        [
            (_META2_EXPR, '\tLD x\n\tLDI 3\n\tLD y\n\tMUL\n\tADD\n\tLDI 2\n\tSUB\n'),
            (_META2_LABELS, '\tTST flag\n\tNOP\nL1\n\tBRZ L1\n'),
            (_META2_STRLIST, "\tSTR 'alpha'\n\tSTR 'beta'\n\tSTR 'gamma'\n"),
            (emit_meta2(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://en.wikipedia.org/wiki/META_II',
    )
    reg(
        'lis69028',
        'python',
        ['-B', '/tools/exp69028a.py', 'lis69028'],
        [
            (_LIS_PLEX_LOOP, 'P=19,ACC=15\n'),
            (_LIS_SET_CASE, 'midwork\n'),
            (_LIS_PROC_EXIT, 'ans=21\n'),
            (emit_lis("a'b\"c\\d\ne\t__INSERT_TABLE__").replace(D, 'Z'), "a'b\"c\\d\ne\tZ"),
        ],
        'https://archive.org/details/the-system-implementation-language-lis',
    )
