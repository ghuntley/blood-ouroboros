# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc(s):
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
        elif o == 0:
            out.append('\\0')
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = '<?hh\necho "' + _esc(a) + '" . "' + D + '" . "' + _esc(b) + '";\n'
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ', d), end=\'\')\n'
    )


labels = {
    'hackppl61019': ['hackppl', 'Facebook Hack-based probabilistic programming language / QuickJS'],
}

wrap = {
    'hackppl61019': emit,
}

tests = [
    (
        '<?hh\n'
        'seed(42);\n'
        '$mu = sample(Normal(10, 1));\n'
        'observe(Normal($mu, 2), $mu);\n'
        'echo "lp=" . round(log_prob(), 2);\n',
        'lp=-3.53',
    ),
    (
        '<?hh\n'
        'function fact($n) {\n'
        '  if ($n <= 1) { return 1; }\n'
        '  return $n * fact($n - 1);\n'
        '}\n'
        'echo fact(5);\n',
        '120',
    ),
    (
        '<?hh\n'
        '$d = Bernoulli(0.5);\n'
        'echo round($d->score(1), 3);\n',
        '-0.693',
    ),
    (
        emit('$v\t"\n__INSERT_TABLE__\nw').replace(D, 'd7X'),
        '$v\t"\nd7X\nw',
    ),
]

bad = [
    '<?hh\necho $undefined;\n',
    '<?hh\necho 1 / 0;\n',
    '<?hh\necho "unclosed;\n',
]


def register(reg):
    reg('hackppl61019', 'qjs', ['--std', '--script', '/tools/exp61019a_hackppl.js'], tests, 'pldb.io/concepts/hackppl.html')
