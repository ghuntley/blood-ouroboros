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


def _escape_valu_sq(s):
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
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        elif c == '\v':
            out.append('\\v')
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_valu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = "'" + _escape_valu_sq(left) + D + _escape_valu_sq(right) + "'"
    prog = (
        'module| table\n'
        '    fun| string args| | > main > int\n'
        '        ' + lit + ' > out\n'
        '    |fun\n'
        '|module\n'
    )
    return _make_source(raw, prog, 'valu93042')


def _encode_mg_piece(s):
    parts = s.split('"')
    out = []
    for idx, p in enumerate(parts):
        if p:
            out.append('"' + p + '"')
        if idx + 1 < len(parts):
            out.append('\'"')
    return ''.join(out)


def emit_mariogolf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'Y|' + _encode_mg_piece(left) + '"' + D + '"' + _encode_mg_piece(right) + '|O\n'
    return _make_source(raw, prog, 'mariogolf93042')


wrap = {
    'valu93042': emit_valu,
    'mariogolf93042': emit_mariogolf,
}


_VALU_CTRL_1 = """\
module| Euclidean
    fun| int a int b > Euclid > int
        repeat| b != 0
            when| a > b
                a - b > a
            other|
                b - a > b
            |other
        |when
        |repeat
        back| a |back
    |fun

    fun| string args| | > main > int
        48 18 > Euclid > out
        ' ' > out
        1071 462 > Euclid > out
        '\\n' > out
    |fun
|module
"""

_VALU_CTRL_2 = """\
module| primes
    fun| int n > Eratosthenes > int
        bool primes | n |
        int l(0), i(0), index_square(3)
        int first, last, factor

        iterate| int k(0)++ < n
            true > primes|k|
        |iterate

        repeat| index_square < n
            when| primes|i|
                0 + index_square > first
                0 + n > last
                i + i + 3 > factor
                false > primes|first|

                repeat| last - first > factor
                    first + factor > first
                    false > primes|first|
                |repeat
            |when
            i + 1 > i
            2 * i * (i + 3) + 3 > index_square
        |repeat

        '2' > out
        iterate| i(0)++ < n
            when| primes|i|
                when| 2 * i + 3 > n
                    break
                |when
                ' ' 2 * i + 3 > out
                l + 1 > l
            |when
        |iterate
        ' count=', l + 1 '\\n' > out
        back| l + 1 |back
    |fun

    fun| string args| | > main > int
        30 > Eratosthenes
    |fun
|module
"""

_VALU_CTRL_3 = """\
module| oop_demo
    class| GCD
        int a int b
        fun| int a int b > Euclid > int
            repeat| b != 0
                when| a > b
                    a - b > a
                other|
                    b - a > b
                |other
                |when
            |repeat
            back| a |back
        |fun
    |class

    fun| string args| | > main > int
        GCD N
        84 > N.a
        36 > N.b
        N.a N.b > N.Euclid > out
        '|' > out
        int arr|4|(|10, 20, 30, 40|)
        arr|2| + arr|0| > out
        '\\n' > out
    |fun
|module
"""

_VALU_CTRL_4 = """\
module| generics
    comp|
        fun| &T a &Op &T b > Result > &T
            back| a Op b |back
        |fun
    |comp

    fun| string args| | > main > int
        float a_fl(1.41) b_fl(1.73)
        int a_int(6) b_int(7)
        a_fl + b_fl > Result > out
        ',' > out
        a_int + b_int > Result > out
        ',' > out
        a_int * b_int > Result > out
        '\\n' > out
    |fun
|module
"""

_MG_CTRL_1 = """\
Mario Golf comment line before header
Y|"Hello, " '" " Golf!"|O
Y|;|O
"""

_MG_CTRL_2 = """\
Y|<12+30<5*4|M
"""

_MG_CTRL_3 = """\
Y||#4<|N
"""

_MG_CTRL_4 = """\
Y|"abc"|&|z={+1}<|z|O
"""


SPECS = {
    'valu93042': (
        'valu-new-semantics-language',
        'Valu left-to-right dataflow language (value > var, module/fun/when/other/repeat/iterate/class/comp pipe blocks, vectors v|n|, in/out streams, back| return, // comments) / CPython WASI',
        'https://github.com/zema26/valu-new-semantics-language',
        [
            (_VALU_CTRL_1, '6 21\n'),
            (_VALU_CTRL_2, '2 3 5 7 11 13 17 19 23 29 count=10\n'),
            (_VALU_CTRL_3, '12|40\n'),
            (_VALU_CTRL_4, '3.14,13,42\n'),
        ],
        [
            'module| bad\n    fun| > main > int\n        unknown_var > out\n    |fun\n|module\n',
            'module| bad\n    fun| > main > int\n        10 / 0 > out\n    |fun\n|module\n',
            'module| unclosed\n    fun| > main > int\n        "hello" > out\n    |fun\n',
        ],
    ),
    'mariogolf93042': (
        'mariogolf',
        'Mario Golf pipe-based stack golfing language (M/L/P/B/T/Y/K| headers, |O/|Q/||/|-/|1/|R/|N/|M returns, stack/arithmetic/loop/conditional pipes, {} blocks, |a= vars, R/I/P/L/Z registers) / CPython WASI',
        'https://github.com/ismael-miguel/mariogolf',
        [
            (_MG_CTRL_1, 'Hello, " Golf!'),
            (_MG_CTRL_2, '20 42'),
            (_MG_CTRL_3, '0\n1\n2\n3\n4'),
            (_MG_CTRL_4, '9899100'),
        ],
        [
            'not a valid mario golf program\n',
            'Y|"unterminated|O\n',
            'Y|1+2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {
    'valu93042': ['/tools/exp93042a.py', '/tools/lang_valu.py'],
    'mariogolf93042': ['/tools/exp93042a.py', '/tools/lang_mariogolf.py'],
}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93042a.py', k], tests, ref)
