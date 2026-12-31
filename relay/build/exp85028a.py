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


def emit_neomatrix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Neo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'neomatrix85028')


def emit_vjc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'vjc85028')


def emit_ovlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('OV wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ovlang85028')


wrap = {
    'neomatrix85028': emit_neomatrix,
    'vjc85028': emit_vjc,
    'ovlang85028': emit_ovlang,
}


# --- Positive controls & negative checks ---

_NEO_CTRL_1 = """\
# Closures, mutable capture, and immediate invocation
func makeCounter() {
    var mut count = 0
    return func() {
        count = count + 1
        return count
    }
}
var counter = makeCounter()
print(counter())
print(counter())
print(counter())
func(x) {
    print("The value is: " + x)
}(42)
"""

_NEO_CTRL_2 = """\
# Matrix arithmetic, transposition, and pipelines
var A = [1, 2, 3 | 4, 5, 6]
var B = [1, 2 | 3, 4 | 5, 6]
var M = A * B
var T = M.transposed
print("dims=" + M.rowlen + "x" + M.collen)
T |> reverse |> print
"""

_NEO_CTRL_3 = """\
# Mutable matrix indexing via while loops and zeros()
var mut m = zeros(2, 3)
var mut i = 0
while (i < m.rowlen) {
    var mut j = 0
    while (j < m.collen) {
        m[i, j] = (i + 1) * (j + 2)
        j = j + 1
    }
    i = i + 1
}
var s = m + [1, 1, 1 | 2, 2, 2]
print(s[1, 2])
print(s.transposed)
"""

_VJC_CTRL_1 = """\
// Functions, casting, loops, and f-strings
truth isEven(number n) {
    return n % 2 == 0;
}

number total = 0;
for (number i from(1 to 6 step 1)) {
    if (isEven(i)) {
        total = total + i * 2;
    } else {
        total = total + i;
    }
}
decimal avg = to_decimal(total) / 6;
writeline(f"total={total},avg={to_number(avg)}");
"""

_VJC_CTRL_2 = """\
/* Arrays, indexing, .length, and while/break/continue */
number[] arr = {3, 1, 4, 1, 5, 9};
number idx = 0;
number acc = 0;
while (idx < arr.length) {
    idx = idx + 1;
    if (arr[idx - 1] == 1) {
        continue;
    }
    if (arr[idx - 1] > 6) {
        break;
    }
    acc = acc + arr[idx - 1];
}
write("acc=");
writeline(acc);
"""

_VJC_CTRL_3 = """\
// Recursion and logical operators
number fact(number k) {
    if (k <= 1) {
        return 1;
    }
    return k * fact(k - 1);
}
truth ok = (fact(5) == 120) && !(false || false);
writeline(ok);
writeline(fact(6));
"""

_OV_CTRL_1 = """\
let values = [4, 8, 15, 16, 23, 42];
let answer = values[1] * values[2] - 78;
print("val=" + str(answer) + ",len=" + str(len(values)));
"""

_OV_CTRL_2 = """\
let a = abs(-14);
let b = sqrt(81);
let c = floor(3.9) + ceil(2.1) + round(4.6);
let lo = min(a, b, c, 5);
let hi = max([a, b, c]);
print(str(lo) + ":" + str(hi) + ":" + type(hi));
"""

_OV_CTRL_3 = """\
let raw = "125";
let n = number(raw);
let q = n / 5;
let r = n % 12;
let tag = type(true) + "|" + type("ok") + "|" + type(q);
print(tag + "=" + str(q + r));
"""


SPECS = {
    'neomatrix85028': (
        'neo-matrix-language',
        'Neo matrix-oriented functional/imperative language (var/mut, [..|..], *, .transposed/.rowlen/.collen, func/closures, |>, while, print) / QuickJS WASI',
        'https://github.com/mkalino1/neo-matrix-language',
        [
            (_NEO_CTRL_1, '1\n2\n3\nThe value is: 42\n'),
            (_NEO_CTRL_2, 'dims=2x2\n| 64.0 28.0 |\n| 49.0 22.0 |\n'),
            (_NEO_CTRL_3, '10\n| 3.0 6.0 |\n| 4.0 8.0 |\n| 5.0 10.0 |\n'),
        ],
        [
            'var x = 10\nx = 20\n',
            'var a = [1, 2 | 3]\n',
            'print(missing_ident)\n',
        ],
    ),
    'vjc85028': (
        'VJC',
        'VJC statically-typed procedure-oriented language (number/decimal/truth/string, arrays, from-to-step, f-strings, write/writeline) / QuickJS WASI',
        'https://github.com/Spencer-1S/VJC',
        [
            (_VJC_CTRL_1, 'total=33,avg=5\n'),
            (_VJC_CTRL_2, 'acc=12\n'),
            (_VJC_CTRL_3, 'true\n720\n'),
        ],
        [
            'number x = "not_a_number";\n',
            'number[] a = {1, 2};\nwriteline(a[5]);\n',
            'writeline(10 / 0);\n',
        ],
    ),
    'ovlang85028': (
        'ov-lang',
        'OV imperative expression/array language (let, arrays, + - * / %, len/str/type/number/abs/sqrt/floor/ceil/round/min/max, print) / QuickJS WASI',
        'https://github.com/uniohu63-bot/ov-lang',
        [
            (_OV_CTRL_1, 'val=42,len=6\n'),
            (_OV_CTRL_2, '5:14:number\n'),
            (_OV_CTRL_3, 'boolean|string|number=30\n'),
        ],
        [
            'print(undefined_var);\n',
            'print(10 / 0);\n',
            'print(10 + "bad");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp85028a_{k}.js'], tests, ref)
