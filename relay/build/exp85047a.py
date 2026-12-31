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


def emit_twostack(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if '\x00' in raw:
        raise ValueError('TwoStack wrapper does not support NUL bytes')
    left, right = raw.split(D)
    left_parts = left.split('"')
    right_parts = right.split('"')

    tokens = []
    for part in left_parts[:-1]:
        if part:
            tokens.append('"' + part + '"')
        tokens.append('34')

    tokens.append('"' + left_parts[-1] + D + right_parts[0] + '"')

    for part in right_parts[1:]:
        tokens.append('34')
        if part:
            tokens.append('"' + part + '"')

    prog = ' '.join(tokens) + '[`]$[.;]$'
    return _make_source(raw, prog, 'twostack85047')


wrap = {
    'twostack85047': emit_twostack,
}


# --- Positive controls & negative checks ---

_TWOSTACK_CTRL_1 = '"Hello, World!"[`]$[.;]$\n'

_TWOSTACK_CTRL_2 = """\
{[`]$[.;]$}~print
{
  "false"print@
}
{;
  "true"
  print@
{}0}
10 10 =
?;@
"""

_TWOSTACK_CTRL_3 = (
    '{[`]$[.;];$}~p$1 1[;${{{$:`0$[:10%48+`10/]$[`];0$p@10.}'
    '{;0$0$"Buzz"10p@{}0}$:`$5%0=?;@}{;0$0$"Fizz"10p@{}0}$:`$3%0=?;@}'
    '{;0$0$"Fizzbuzz"10p@{}0}$:`$:3%0=\\5%0=&?;@$1+:16<]\n'
)

_TWOSTACK_CTRL_4 = """\
0[ Compute 2**5 + 3*4 - 7 = 37, print label and digits ];
"res="[`]$[.;]$
0$
2 5** 3 4* + 7 -
[:10%48+`10/];
$[.;];
10.;
"""

_TWOSTACK_CTRL_3_WANT = (
    '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzbuzz\n'
)


SPECS = {
    'twostack85047': (
        'TwoStack',
        'Two-stack GolfScript/Brainfuck-inspired esolang (arithmetic, logic, ~ aliases, @/? jumps, $/` stacks, [...] loops) / CPython WASI',
        'https://github.com/jpsheehan/TwoStack',
        [
            (_TWOSTACK_CTRL_1, 'Hello, World!'),
            (_TWOSTACK_CTRL_2, 'true'),
            (_TWOSTACK_CTRL_3, _TWOSTACK_CTRL_3_WANT),
            (_TWOSTACK_CTRL_4, 'res=37\n'),
        ],
        [
            '"unterminated string\n',
            '1 +\n',
            'missingalias@\n',
            '10 0/\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85047a.py', k], tests, ref)
