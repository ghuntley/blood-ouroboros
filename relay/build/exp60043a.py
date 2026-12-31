D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_sq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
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


def emit_twopak(raw):
    left, right = raw.split(D)
    parts = ['begin\n']
    for ch in _chunk(left):
        parts.append("write '" + _esc_sq(ch) + "';\n")
    parts.append("write '" + D + "';\n")
    for ch in _chunk(right):
        parts.append("write '" + _esc_sq(ch) + "';\n")
    parts.append('end ;\n')
    return _make_source(raw, ''.join(parts), 'twopak60043')


def dyn(d, k='twopak60043'):
    assert d.isascii()
    return _esc_sq(d)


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


wrap = {'twopak60043': emit_twopak}

labels = {
    'twopak60043': [
        '2-pak',
        '1975 Toronto AI language with coroutines, records, graph DB, pattern matching and backtracking / CPython WASI',
    ]
}

TESTS = [
    (
        "/* Coroutine generator (IJCAI 1975 section 4.1) */\n"
        "coroutine FRUIT_GEN()\n"
        "begin\n"
        "  string FRUIT ;\n"
        "  FRUIT := 'CHERRY' ;\n"
        "  detach ;\n"
        "  while true do\n"
        "    case FRUIT of\n"
        "      'CHERRY' : FRUIT := 'LEMON' ;\n"
        "      'LEMON'  : FRUIT := 'ORANGE' ;\n"
        "      'ORANGE' : FRUIT := 'APPLE' ;\n"
        "      'APPLE'  : FRUIT := 'CHERRY' ;\n"
        "    end ;\n"
        "    detach ;\n"
        "  end ;\n"
        "end ;\n"
        "procedure SPIN( ref ( FRUIT_GEN ) RING ; integer I )\n"
        "begin\n"
        "  while I > 0 do\n"
        "    invoke RING ;\n"
        "    I := I - 1 ;\n"
        "  end ;\n"
        "end ;\n"
        "ref ( FRUIT_GEN ) F1, F2 ;\n"
        "F1 := FRUIT_GEN() ;\n"
        "F2 := FRUIT_GEN() ;\n"
        "SPIN( F1 , 2 ) ;\n"
        "SPIN( F2 , 1 ) ;\n"
        "write F1.FRUIT || ':' || F2.FRUIT || '\\n' ;\n",
        "ORANGE:LEMON\n",
    ),
    (
        "/* List pattern matching, graph DB, backtracking, and macro (IJCAI 1975) */\n"
        "macro 'SAY' replaced by 'write' ;\n"
        "var CURSOR ;\n"
        "var X ;\n"
        "list REST ;\n"
        "boolean procedure MATCH_ATOM( string S1 )\n"
        "begin\n"
        "  if type(CURSOR) ~= 'LIST' then return false ; end ;\n"
        "  if car(CURSOR) = S1 then CURSOR := cdr(CURSOR) ; return true ; else return false ; end ;\n"
        "end ;\n"
        "boolean procedure SET( var T )\n"
        "begin\n"
        "  if type(CURSOR) ~= 'LIST' then return false ; end ;\n"
        "  T := car(CURSOR) ; CURSOR := cdr(CURSOR) ; return true ;\n"
        "end ;\n"
        "boolean procedure REM( var T )\n"
        "begin\n"
        "  if type(CURSOR) ~= 'LIST' then return false ; end ;\n"
        "  T := CURSOR ; CURSOR := null ; return true ;\n"
        "end ;\n"
        "boolean OK ;\n"
        "OK := match(<: MATCH_ATOM('FOO'), SET(X), REM(REST) :>, <'FOO', 'BAR', 'BAZ'>) ;\n"
        "addedge('N1', 'EDGE', 'N2') ;\n"
        "integer N ;\n"
        "N := 10 ;\n"
        "newcontext ;\n"
        "N := 99 ;\n"
        "backtrack ;\n"
        "SAY OK, '|', X, '|', REST, '|', outedges('N1', 'EDGE'), '|', N, '\\n' ;\n",
        "true|BAR|<BAZ>|<N2>|10\n",
    ),
    (
        "/* Records, recursion, var params, compile/eval/apply */\n"
        "record NODE ( ref ( NODE ) LLINK, RLINK ; string LABEL ) ;\n"
        "procedure COLLECT( ref ( NODE ) T ; var string OUT )\n"
        "begin\n"
        "  if T = null then return ; end ;\n"
        "  COLLECT( T.LLINK , OUT ) ;\n"
        "  OUT := OUT || T.LABEL ;\n"
        "  COLLECT( T.RLINK , OUT ) ;\n"
        "end ;\n"
        "integer procedure MUL2( integer K )\n"
        "begin\n"
        "  return K * 2 ;\n"
        "end ;\n"
        "ref ( NODE ) ROOT ;\n"
        "ROOT := NODE( NODE(null, null, 'A'), NODE(null, null, 'C'), 'B' ) ;\n"
        "string ACC ;\n"
        "ACC := '' ;\n"
        "COLLECT( ROOT , ACC ) ;\n"
        "integer Z ;\n"
        "Z := 7 ;\n"
        "expr E ;\n"
        "E := compile('Z * 3 + 1') ;\n"
        "write ACC, '=', eval(E), '/', apply('MUL2', Z), '\\n' ;\n",
        "ABC=22/14\n",
    ),
    (
        emit_twopak("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
        "a'b\\c\nd\nZ",
    ),
]

bad = {
    'twopak60043': [
        "integer X ; X := 'not_an_int' ;\n",
        "UNDECLARED := 5 ;\n",
        "integer X ; X := 10 / 0 ;\n",
        "if true then write 'missing_end' ;\n",
        "write 'unterminated ;\n",
    ]
}


def register(reg):
    reg('twopak60043', 'python', ['-B', '/tools/exp60043a.py', 'twopak60043'], TESTS, 'pldb.io/concepts/2-pak.html')
