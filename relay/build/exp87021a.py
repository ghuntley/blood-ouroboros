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


def emit_kirklang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'ghost out = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'kirklang87021')


wrap = {
    'kirklang87021': emit_kirklang,
}


# --- Positive controls & negative checks ---

_KIRK_CTRL_1 = """\
ghost output;
book n = 16;
book k = 1;

while (sub n k) (
    imp
        (if (mod k 15) (output = "fizzbuzz") (if (mod k 3) (output = "fizz") (if (mod k 5) (output = "buzz") (output = k))))
        (output = "\\n")
        (k = add k 1)
);
"""

_KIRK_CTRL_2 = """\
ghost g;
book x = 1;
book f_brew = brew (g = x);
book f_fun = fun (g = x);
x = 2;
do f_brew;
g = ":";
do f_fun;
g = "\\n";
"""

_KIRK_CTRL_3 = """\
ghost out;
shelf stk = "bottom";
stk = mul 2 3 4;
stk = div 15 2;
out = concat stk "|" stk "|" stk "\\n";
"""

_KIRK_CTRL_4 = """\
ghost out;
book n = -7;
book c = 0;
book inc = brew (imp (c = add c 1) (out = concat c ","));
out = concat (mod n 4) " ";
do inc;
do inc;
if (n) (out = "zero") (out = "neg");
out = "\\n";
"""


SPECS = {
    'kirklang87021': (
        'Kirklang',
        'Kirklang imperative/functional/stack language (book globals, shelf LIFO stacks, ghost stdin/stdout I/O, fun/brew/do, if/while/imp with 0. truthiness/falsiness, prefix add/mul/concat/sub/div/mod) / CPython WASI',
        'https://github.com/PMKielstra/Kirklang',
        [
            (
                _KIRK_CTRL_1,
                '1.\n2.\nfizz\n4.\nbuzz\nfizz\n7.\n8.\nfizz\nbuzz\n11.\nfizz\n13.\n14.\nfizzbuzz\n',
            ),
            (_KIRK_CTRL_2, '1.:2.\n'),
            (_KIRK_CTRL_3, '7.5|24.|bottom\n'),
            (_KIRK_CTRL_4, '-3. 1.,2.,neg\n'),
        ],
        [
            'undeclared = 1;\n',
            'shelf s; ghost g = s;\n',
            'ghost g = div 10 0;\n',
            'ghost g = "unterminated;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87021a.py', k], tests, ref)
