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


def emit_cuel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if '\x00' in raw:
        raise ValueError('CUEL zero-terminated strings cannot encode NUL bytes')

    pad = '        '
    nl_count = raw.count('\n')
    use_nl_fn = nl_count >= 2

    lines = ['MAIN:']
    i = 0
    n = len(raw)

    while i < n:
        c = raw[i]
        o = ord(c)
        if 32 <= o <= 126 and c != '"':
            j = i + 1
            while j < n:
                cj = raw[j]
                oj = ord(cj)
                if 32 <= oj <= 126 and cj != '"':
                    j += 1
                else:
                    break
            lines.append(f'{pad}"{raw[i:j]}"')
            lines.append(f'{pad}puts')
            i = j
        elif c == '\n' and use_nl_fn:
            lines.append(f'{pad}cal N')
            i += 1
        else:
            j = i + 1
            while j < n:
                cj = raw[j]
                oj = ord(cj)
                if (32 <= oj <= 126 and cj != '"') or (cj == '\n' and use_nl_fn):
                    break
                j += 1
            chunk = raw[i:j]
            lines.append(f'{pad}0')
            for ch in reversed(chunk):
                lines.append(f'{pad}{ord(ch)}')
            lines.append(f'{pad}puts')
            i = j

    if len(lines) == 1:
        lines.append(f'{pad}""')
        lines.append(f'{pad}puts')

    if use_nl_fn:
        lines.append('')
        lines.append('N:')
        lines.append(f'{pad}0')
        lines.append(f'{pad}10')
        lines.append(f'{pad}puts')

    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'cuel86046')


wrap = {
    'cuel86046': emit_cuel,
}


# --- Positive controls & negative checks ---

_CUEL_CTRL_1 = """\
MAIN:
        "res="
        puts
        10
        25
        +
        3
        *
        5
        -
        10
        /
        dup
        putn
        " mod="
        puts
        3
        %
        neg
        putn
"""

_CUEL_CTRL_2 = """\
MAIN:
        "6!="
        puts
        1
        6
        dup
        cgz FACT
        pop
        putn

FACT:
        dup
        swx
        *
        swp
        1
        -
        dup
        cgz FACT
"""

_CUEL_CTRL_3 = """\
MAIN:
        10
        20
        30
        rcw
        putn
        rcc
        putn
        0
        caz ZERO-FN
        5
        cnz NZ-FN
        0
        3
        -
        clz NEG-FN

ZERO-FN:
        "Z"
        puts

NZ-FN:
        "N"
        puts

NEG-FN:
        "L"
        puts
"""

_CUEL_CTRL_4 = """\
MAIN:
        0
        5
        dup
        cgz STEP
        pop
        "sum="
        puts
        putn
        "!"
        "ABC"
        pop
        puts
        puts

STEP:
        dup
        swx
        +
        swp
        1
        -
        dup
        cgz STEP
"""


SPECS = {
    'cuel86046': (
        'CUEL',
        'CUEL stack-based concatenative language (MAIN:/functions, cal/caz/cnz/cgz/clz, swp/swx/rcw/rcc/dup/pop, neg/+/*/-/%//, putn/puts, ASCII strings) / CPython WASI',
        'https://github.com/CalAboose/CUEL',
        [
            (_CUEL_CTRL_1, 'res=10 mod=-1'),
            (_CUEL_CTRL_2, '6!=720'),
            (_CUEL_CTRL_3, '2030ZNL'),
            (_CUEL_CTRL_4, 'sum=15BC!'),
        ],
        [
            'MAIN:\n    "bad indent"\n    puts\n',
            'MAIN:\n        cal NO-SUCH-FN\n',
            'FOO:\n        1\n        putn\n',
            'MAIN:\n        pop\n',
            'MAIN:\n        5\n        0\n        /\n        putn\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86046a.py', k], tests, ref)
