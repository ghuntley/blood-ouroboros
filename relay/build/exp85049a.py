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


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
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


def emit_dukkha(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "print('" + _escape_py_str(left) + D + _escape_py_str(right) + "');\n"
    return _make_source(raw, prog, 'dukkha85049')


def emit_polcr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PolCr wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'pout("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'polcr85049')


wrap = {
    'dukkha85049': emit_dukkha,
    'polcr85049': emit_polcr,
}


# --- Positive controls & negative checks ---

_DUKKHA_CTRL_1 = """\
let answer = '42';
let message = 'The answer is';
print(message + ' ' + answer + '\\n');
"""

_DUKKHA_CTRL_2 = """\
let x = 2 ** 3 * 5 - -4;
if x > 40 and not (x == 44) {
    print('high');
} else if x == 44 or false {
    print('exact:' + '44');
} else {
    print('low');
}
"""

_DUKKHA_CTRL_3 = """\
let i = 0;
let sum = 0;
while i < 6 {
    i = i + 1;
    if i == 3 {
        continue;
    }
    sum = sum + i;
} else {
    print('done:');
    print(sum);
}
{
    let sum = 99;
    print('|');
    print(sum);
}
print('|');
print(sum);
"""

_DUKKHA_CTRL_4 = """\
let n = 10;
while n > 0 {
    n = n - 3;
    if n == 4 {
        break;
    }
} else {
    print('no_break');
}
print(n);
"""

_POLCR_CTRL_1 = """\
# Basic variables, strings, and arithmetic
polser s = "asd" + "!"
pout(s * 2)
pout(2 ^ 5 - 10 % 3)
pout(15 / 3)
"""

_POLCR_CTRL_2 = """\
# List operations and built-in predicates/conversions
polser xs = [1, 2, 3]
polser xs = xs + 4
polser xs = xs - 1
polser ys = xs * [5, 6]
pout(ys)
pout(ys / 2)
pout(es_lista(ys))
pout(es_numero(redondear(3.9)))
pout(entero(7.8))
"""

_POLCR_CTRL_3 = """\
# Conditionals, desde loop, and mientras loop
polser acc = 0
desde i = 1 hasta 8 paso 2 entonces
    si i == 3 entonces
        polser acc = acc + 10
    sino_si i > 3 entonces
        polser acc = acc + i
    sino
        polser acc = acc + 1
    fin
fin
polser k = 3
mientras k > 0 entonces
    polser acc = acc + k
    polser k = k - 1
fin
pout(acc)
"""

_POLCR_CTRL_4 = """\
# Functions, recursion, and first-class function values
funcion fact(n)
    si n <= 1 entonces
        retornar 1
    sino
        retornar n * fact(n - 1)
    fin
fin
polser f = fact
pout(es_funcion(f))
pout(f(6))
"""


SPECS = {
    'dukkha85049': (
        'dukkha',
        'Dukkha stack-VM imperative language (let, print, { ... } blocks, if/else if/else, while/else, break/continue) / CPython WASI',
        'https://github.com/rsazizov/dukkha',
        [
            (_DUKKHA_CTRL_1, 'The answer is 42\n'),
            (_DUKKHA_CTRL_2, 'exact:44'),
            (_DUKKHA_CTRL_3, 'done:18|99|18'),
            (_DUKKHA_CTRL_4, '4'),
        ],
        [
            'print(missing_var);\n',
            'let x = 10\nprint(x);\n',
            'break;\n',
            'print(1 / 0);\n',
        ],
    ),
    'polcr85049': (
        'PolCr',
        'PolCr Spanish-keyword interpreted language (polser, si/sino_si/sino, desde/hasta/paso, mientras, funcion, pout, list ops) / CPython WASI',
        'https://github.com/patopolser/PolCr',
        [
            (_POLCR_CTRL_1, 'asd!asd!\n31\n5\n'),
            (_POLCR_CTRL_2, '[1, 3, 4, 5, 6]\n4\ntrue\ntrue\n7\n'),
            (_POLCR_CTRL_3, '29\n'),
            (_POLCR_CTRL_4, 'true\n720\n'),
        ],
        [
            'pout(missing_var)\n',
            'pout([1, 2] / 5)\n',
            'si 1 == 1 entonces\n    pout(1)\n',
            'pout(10 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85049a.py', k], tests, ref)
