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


def _escape_kemlang(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported control byte 0x{o:02x} for kemlang-py')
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


def emit_kemlangpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kemlang-py bhai bol emits trailing LF; raw must end with LF')
    left, right = raw[:-1].split(D)
    prog = (
        'kem bhai\n'
        'bhai bol "' + _escape_kemlang(left) + D + _escape_kemlang(right) + '"\n'
        'aavjo bhai\n'
    )
    return _make_source(raw, prog, 'kemlangpy90046')


wrap = {
    'kemlangpy90046': emit_kemlangpy,
}


_KEM_CTRL_1 = """\
kem bhai
// Variables, arithmetic, precedence, and auto-casting +
aa x che 10
aa y che 5

bhai bol "Sum: " + (x + y)
bhai bol "Product: " + (x * y)
bhai bol "Rem: " + (23 % y)
bhai bol "x > y: " + (x > y)
bhai bol "Neg: " + (-x + 3)
aavjo bhai
"""

_KEM_CTRL_2 = """\
kem bhai
// Conditionals (jo / nahi to) and lexical block shadowing
aa age che 25
aa label che "outer"

jo age >= 18 {
    aa label che "inner"
    bhai bol "adult:" + label
} nahi to {
    bhai bol "minor"
}

bhai bol "after:" + label

jo age < 18 {
    bhai bol "fail"
} nahi to {
    bhai bol "pass:" + (age == 25) + ":" + (age != 10)
}
aavjo bhai
"""

_KEM_CTRL_3 = """\
kem bhai
// Post-test loop (farvu ... jya sudhi) with aagal vado (continue) & tame jao (break)
aa i che 0
aa acc che 0
farvu {
    i che i + 1
    jo i == 3 {
        aagal vado
    }
    jo i > 5 {
        tame jao
    }
    acc che acc + i
    bhai bol "step=" + i
} jya sudhi bhai chhe
bhai bol "acc=" + acc

aa done che bhai nathi
aa k che 10
farvu {
    k che k - 4
} jya sudhi done
bhai bol "once=" + k
aavjo bhai
"""

_KEM_CTRL_4 = """\
kem bhai
// Fibonacci via farvu ... jya sudhi and string escapes
aa a che 0
aa b che 1
aa n che 0
farvu {
    aa tmp che a + b
    a che b
    b che tmp
    n che n + 1
} jya sudhi n < 8
bhai bol "fib8=" + a + "\\t\\"ok\\"\\\\n"
aavjo bhai
"""


SPECS = {
    'kemlangpy90046': (
        'kemlang-py',
        'KemLang Gujarati-keyword imperative language (kem bhai ... aavjo bhai, // comments, bhai bol, aa ... che / che, jo/nahi to, farvu ... jya sudhi, tame jao/aagal vado, bhai chhe/bhai nathi, bapu tame bolo, string escapes & + casting) / CPython WASI',
        'https://github.com/sanketmuchhala/kemlang-py',
        [
            (_KEM_CTRL_1, 'Sum: 15\nProduct: 50\nRem: 3\nx > y: true\nNeg: -7\n'),
            (_KEM_CTRL_2, 'adult:inner\nafter:outer\npass:true:true\n'),
            (_KEM_CTRL_3, 'step=1\nstep=2\nstep=4\nstep=5\nacc=12\nonce=6\n'),
            (_KEM_CTRL_4, 'fib8=21\t"ok"\\n\n'),
        ],
        [
            'bhai bol "missing fences"\n',
            'kem bhai\n  bhai bol "missing end fence"\n',
            'kem bhai\n  undeclared che 5\n  bhai bol undeclared\naavjo bhai\n',
            'kem bhai\n  bhai bol 10 / 0\naavjo bhai\n',
            'kem bhai\n  tame jao\naavjo bhai\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90046a.py', k], tests, ref)
