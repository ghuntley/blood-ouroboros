D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def _encode_trappy_str_parts(s):
    """Encode an ASCII string into Trappy string-concatenation terms using documented \\n and chr()."""
    if not s:
        return []
    parts = []
    buf = []

    def flush_buf():
        if buf:
            parts.append('"' + ''.join(buf) + '"')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '\n':
            buf.append('\\n')
        elif 32 <= o <= 126 and ch not in ('"', '\\'):
            buf.append(ch)
        else:
            flush_buf()
            parts.append(f'chr({o})')
    flush_buf()
    return parts


def emit_trappy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Trappy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)

    # Keep __INSERT_TABLE__ contiguous inside a double-quoted literal.
    left_parts = _encode_trappy_str_parts(left)
    right_parts = _encode_trappy_str_parts(right)

    # Merge contiguous double-quoted literal adjacent to __INSERT_TABLE__ when possible.
    if left_parts and left_parts[-1].startswith('"') and left_parts[-1].endswith('"'):
        mid = left_parts.pop()[:-1] + D
    else:
        mid = '"' + D

    if right_parts and right_parts[0].startswith('"') and right_parts[0].endswith('"'):
        mid = mid + right_parts.pop(0)[1:]
    else:
        mid = mid + '"'

    expr_parts = [*left_parts, mid, *right_parts]
    prog = 'trst\nout ' + ' + '.join(expr_parts) + '\ntren\n'
    return _make_source(raw, prog, 'trappy93011')


wrap = {
    'trappy93011': emit_trappy,
}


_TRAPPY_CTRL_1 = """\
// Variables (mh/txt/txtf), fn/call, ifr/efr/else, gan/out
trst
    # Compute weighted score and classify grade
    fn mix a:b
        mh a * 3 + b eq res
        return res
    tren

    mh 10 eq x
    mh x + 4 eq y
    call mix x:y tit total
    txt "Knight" tit hero
    txtf "{hero}:{total}" tit banner
    gan banner

    ifr total sm 40
        out "EXACT40"
    efr total > 40
        out "ABOVE:" + to_str(total)
    else
        out "BELOW"
    tren

    mh 0 eq flag
    ifr flag sm 0 then mh 7 eq flag
    out "flag=" + to_str(flag)
tren
"""

_TRAPPY_CTRL_2 = """\
// Dictionaries, JSON round-trip, brch/cas/othr, fdel
trst
    dict tit profile
    dset profile:"hero":"TrappyKnight"
    dset profile:"gold":1200
    dset profile:"level":8
    dget profile:"gold" tit g
    dhas profile:"level" tit has_lvl
    dkeys profile tit ks
    json_dump profile tit packed
    json_parse packed tit unpacked
    dget unpacked:"hero" tit hname
    out hname + "|" + to_str(g) + "|" + to_str(has_lvl) + "|" + to_str(llen(ks))

    ddel profile:"gold"
    dhas profile:"gold" tit has_gold
    txt "temp" tit scratch
    fdel scratch

    brch unpacked["level"]
        cas 7
            out "tier:seven"
        cas 8
            out "tier:eight:" + to_str(has_gold)
        othr
            out "tier:other"
    tren
tren
"""

_TRAPPY_CTRL_3 = """\
// While loop, break/continue, list ops, matrix indexing, boolean precedence
trst
    mh [2, 4, 1] eq stats
    stats[0] = 50
    lpush stats:9
    lpop stats tit popped
    lset stats:1:12
    lget stats:1 tit second
    linsert stats:1:99
    mh lslice(stats, 0, 3) eq head

    mh [[0, 1], [2, 3]] eq matrix
    matrix[1][0] = 88

    mh 0 eq i
    mh 0 eq acc
    while i < 10
        mh i + 1 eq i
        ifr (i % 2 sm 0) || (i sm 3)
            cnt
        tren
        ifr i > 7 && not false
            break
        tren
        mh acc + i eq acc
    tren

    mh (true and not false) || false eq ok
    out to_str(popped) + "|" + to_str(second) + "|" + to_str(head) + "|" + to_str(matrix[1][0]) + "|" + to_str(acc) + "|" + to_str(ok) + "|" + to_str(lcontains(stats, 99))
tren
"""

_TRAPPY_CTRL_4 = """\
// Recursion, try/catch, string & conversion suite
trst
    func fact(n)
        ifr n <= 1
            return 1
        tren
        return n * fact(n - 1)
    tren

    try
        mh 10 / 0 eq boom
    catch err
        txt ssub(err, 0, 8) tit caught
    tren

    txt strim("  Trappy-v2  ") tit raw_s
    mh ssplit(slower(raw_s), "-") eq parts
    txt sjoin(parts, "_") tit joined
    txt sreplace(supper(joined), "V2", "200") tit final_s

    mh ord("A") + 2 eq code
    txt chr(code) + sget(final_s, 0) tit ch_pair
    out to_str(fact(6)) + "|" + caught + "|" + final_s + "|" + ch_pair + "|" + to_str(slen(final_s)) + "|" + to_str(sfind(final_s, "200")) + "|" + to_str(is_digit("42")) + "|" + to_str(is_alpha("trappy")) + "|" + type_of(to_float(to_num("19"))) + "|" + to_str(clamp(150, 0, 100))
tren
"""


SPECS = {
    'trappy93011': (
        'Trappy',
        'Trappy block-delimited language (trst/tren, mh..eq, txt..tit/txtf, fdel, ifr/efr/else, brch/cas/othr, while/break/cnt, fn/func/call, try/catch, dicts/lists/JSON, string/chr suite, out/gan) / CPython WASI',
        'https://github.com/ashoccompany/Trappy',
        [
            (_TRAPPY_CTRL_1, 'Knight:44\nABOVE:44\nflag=7\n'),
            (_TRAPPY_CTRL_2, 'TrappyKnight|1200|true|3\ntier:eight:false\n'),
            (_TRAPPY_CTRL_3, '9|12|[50, 99, 12]|88|13|true|true\n'),
            (_TRAPPY_CTRL_4, '720|Division|TRAPPY_200|CT|10|7|true|true|float|100\n'),
        ],
        [
            'out "missing trst wrapper"\n',
            'trst\n    out undefined_variable\ntren\n',
            'trst\n    out "bad" + 1\ntren\n',
            'trst\n    mh 10 / 0 eq z\ntren\n',
            'trst\n    lget [1, 2]:5 tit bad_idx\ntren\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'trappy93011': ['/tools/exp93011a.py', '/tools/lang_trappy.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93011a.py', k], tests, ref)
