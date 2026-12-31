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


def _escape_nova_dq(s):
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


def emit_nova(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '<module> TableWrap\n'
        '    <fun> string args[] : main int\n'
        '        "' + _escape_nova_dq(left) + D + _escape_nova_dq(right) + '" : out\n'
        '        <return> 0 </return>\n'
        '    </fun>\n'
        '</module>\n'
    )
    return _make_source(raw, prog, 'nova93049')


wrap = {
    'nova93049': emit_nova,
}


_NOVA_CTRL_1 = """\
<module> Euclidean
    <fun> int a, int b : Euclid int
        <while> b != 0
            <if> a > b
                a - b : a
            <else>
                b - a : b
            </else>
            </if>
        </while>
        <return> a </return>
    </fun>

    <fun> string args[] : main int
        int x(48), y(18)
        'gcd=' : out
        x, y : Euclid : out
        ',' : out
        1071, 462 : Euclid : out
        '\\n' : out
        <return> 0 </return>
    </fun>
</module>
"""

_NOVA_CTRL_2 = """\
<module> primes
    <fun> int n : Eratosthenes
        bool primes[n]
        int l(0), i(0), index_square(3)
        int first, last, factor

        <for> int k(0)++ < n
            true : primes[k]
        </for>

        <while> index_square < n
            <if> primes[i]
                0 + index_square : first
                0 + n : last
                i + i + 3 : factor
                false : primes[first]

                <while> last - first > factor
                    first + factor : first
                    false : primes[first]
                </while>
            </if>
            i + 1 : i
            2 * i * (i + 3) + 3 : index_square
        </while>

        ' 2' : out
        <for> i(0)++ < n
            <if> primes[i]
                <if> 2 * i + 3 > n
                    break
                </if>
                ' ' 2 * i + 3 : out
                l + 1 : l
            </if>
        </for>

        '\\n number : ' l : out
        '\\n' : out
    </fun>

    <fun> main int
        20 : Eratosthenes
        <return> 0 </return>
    </fun>
</module>
"""

_NOVA_CTRL_3 = """\
<html>
<body>
<Nova>
<intermodular>
    <link> in2out.nova </link>
    <fun> int a, int b : Euclid int </fun>
</intermodular>

<module> ClassDemo
    <class> GCD
        int a, b
        <fun> int a, int b : Euclid int
            <while> b != 0
                <if> a > b
                    a - b : a
                <else>
                    b - a : b
                </else>
                </if>
            </while>
            <return> a </return>
        </fun>
    </class>

    <fun> string args[] : main int
        // Class instance, initialized array, and primitive types
        GCD N
        84 : N.a
        30 : N.b
        int nums[4]([10, 20, 30, 40])
        string s("abcde")
        bool ok(true)
        float pi(3.5)
        'html-gcd=' : out
        N.a, N.b : N.Euclid : out
        '|arr=' nums[2] '|s=' s '|b=' ok '|f=' pi '\\n' : out
        <return> 0 </return>
    </fun>
</module>
</Nova>
</body>
</html>
"""

_NOVA_CTRL_4 = """\
<module> LogicAndRec
    <fun> int n : Fib int
        <if> n <= 1
            <return> n </return>
        </if>
        int a, b
        n - 1 : Fib : a
        n - 2 : Fib : b
        <return> a + b </return>
    </fun>

    <fun> int x, int y : Sum int
        <return> x + y </return>
    </fun>

    <fun> int v : Double int
        <return> v * 2 </return>
    </fun>

    <fun> main int
        int q, r
        23 / 5 : q
        23 % 5 : r
        bool flag(not false and (q == 4 or r == 9))
        'fib=' : out
        7 : Fib : out
        '|pipe=' : out
        4, 5 : Sum : Double : out
        '|qr=' q ',' r '|flag=' flag '|esc=' "q=\\"ok\\"\\\\t\\t\\n" : out
        <return> 0 </return>
    </fun>
</module>
"""


SPECS = {
    'nova93049': (
        'nova-new-language-new-syntax',
        'Nova left-to-right dataflow language (value : var reversed assignment, <module>/<fun>/<if>/<else>/<while>/<for>/<return>/<class>/<intermodular>/<Nova> tagged blocks, // comments, int/float/char/string/bool/arrays, C-rooted escapes, : out stdout) / CPython WASI',
        'https://github.com/zema26/nova-new-language-new-syntax',
        [
            (_NOVA_CTRL_1, 'gcd=6,21\n'),
            (_NOVA_CTRL_2, ' 2 3 5 7 11 13 17 19\n number : 7\n'),
            (_NOVA_CTRL_3, 'html-gcd=6|arr=30|s=abcde|b=true|f=3.5\n'),
            (_NOVA_CTRL_4, 'fib=13|pipe=18|qr=4,3|flag=true|esc=q="ok"\\t\t\n'),
        ],
        [
            '<module> Bad\n    <fun> main int\n        10 : undeclared_x\n    </fun>\n</module>\n',
            '<module> Bad\n    <fun> main int\n        <if> true\n            "hi" : out\n    </fun>\n</module>\n',
            '<module> Bad\n    <fun> main int\n        10 / 0 : out\n    </fun>\n</module>\n',
            '<fun> main int\n    "no module" : out\n</fun>\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93049a.py', k], tests, ref)
