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


def _escape_sc_dq(s):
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
            out.append('\\u{%04x}' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_sc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('sc wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_sc_dq(left) + D + _escape_sc_dq(right) + '"\n'
    return _make_source(raw, prog, 'sc93015')


wrap = {
    'sc93015': emit_sc,
}


_SC_CTRL_1 = """\
print 2**100;
print -2**2;
print 2**3**2;
print 1 == 1.0;
print 1 == 2 == false;
print 2.0 / 3;
print sqrt(2);
print gcd(12, 18);
print factorial(20);
print is_prime(2**61 - 1);
print powm(2, 10, 1000)
"""

_SC_CTRL_2 = """\
sum = 0;
for (i = 0; i < 6; i = i + 1) {
    if (i == 2) continue;
    if (i == 5) break;
    sum = sum + i
};
print sum;
print i;
n = 3;
while (n > 0) {
    print n;
    n = n - 1
};
print -7 / 2;
print -7 % 2;
print -7 >> 1;
print 1 << 4
"""

_SC_CTRL_3 = """\
s = "A\\t\\"B\\"\\n\\u{0043}\\\\D";
print s + "!";
"hi" == "hi";
"hi" != "HI";
print abs(-2**64);
print floor(2**70);
print floor(3.75);
print fibonacci(50);
print binomial(10, 3)
"""

_SC_CTRL_4 = """\
print pi();
print hypot(3, 4);
print log(8, 2);
print next_prime(100);
print lucnum(10);
print min(2**80, 2**81);
if (0.1 + 0.2 == 0.3) print "dec_ok"; else print "fail"
"""


SPECS = {
    'sc93015': (
        'arbitrary-precision-programming-language',
        'sc arbitrary-precision compiler & stack VM (GMP-style ints, 256-bit floats, strict bools, flat-scope vars, if/else/while/for/break/continue, right-assoc ** > unary -, non-chaining comparisons, math builtins, \\n/\\t/\\r/\\"/\\\\/\\u{XXXX} strings, print stdout) / CPython WASI',
        'https://github.com/bakadayonya/arbitrary-precision-programming-language',
        [
            (
                _SC_CTRL_1,
                '1267650600228229401496703205376\n'
                '-4\n'
                '512\n'
                'true\n'
                'true\n'
                '0.66666666666666666666666666666666666666666666666666666666666666666666666666667\n'
                '1.4142135623730950488016887242096980785696718753769480731766797379907324784621\n'
                '6\n'
                '2432902008176640000\n'
                'true\n'
                '24\n',
            ),
            (
                _SC_CTRL_2,
                '8\n5\n3\n2\n1\n-3\n-1\n-3\n16\n',
            ),
            (
                _SC_CTRL_3,
                'A\t"B"\nC\\D!\ntrue\ntrue\n18446744073709551616\n1180591620717411303424\n3\n12586269025\n120\n',
            ),
            (
                _SC_CTRL_4,
                '3.1415926535897932384626433832795028841971693993751058209749445923078164062862\n'
                '5\n'
                '3\n'
                '101\n'
                '123\n'
                '1208925819614629174706176\n'
                'dec_ok\n',
            ),
        ],
        [
            'if (1) { print "bad" }\n',
            'print 1 < 2 < 3\n',
            'print 1 == "1"\n',
            'print missing_var\n',
            'break\n',
            'print "bad\\q"\n',
            '{ print 1 } print 2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {
    k: {
        'id': k,
        'name': name,
        'description': desc,
        'reference': ref,
        'vm': 'python',
        'args': ['-B', '/tools/exp93015a.py', k, '--set', 'max-string-bytes=16777216'],
    }
    for k, (name, desc, ref, _, _) in SPECS.items()
}
tools = {
    'exp93015a.py': 'tools/exp93015a.py',
    'lang_sc.py': 'tools/lang_sc.py',
}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93015a.py', k, '--set', 'max-string-bytes=16777216'], tests, ref)
