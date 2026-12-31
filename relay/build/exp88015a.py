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


def emit_cicekliscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'cicekli.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'cicekliscript88015')


wrap = {
    'cicekliscript88015': emit_cicekliscript,
}


# --- Positive controls & negative checks ---

_CCL_CTRL_1 = """\
# Named functions, recursion, closures, and comments
// C++ line comment
/* Block comment */
def add(a, b) {
    return a + b;
};

def fib(n) {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
};

square = cicekli.deffunction(x) {
    return x * x;
};

cicekli.print("sum=");
cicekli.println(add(15, 25), "fib10=", fib(10), "sq6=", square(6));
"""

_CCL_CTRL_2 = """\
# Conditionals (if/elif/else), ternary, and boolean logic
score = 88;
if (score >= 90) {
    grade = "A";
} elif (score >= 80) {
    grade = "B";
} elif (score >= 70) {
    grade = "C";
} else {
    grade = "F";
};

active = true;
nothing = null;
tag = active and not (score < 50) ? "pass" : "fail";
cicekli.println("grade=" + grade, "tag=" + tag, "nothing=", nothing);
"""

_CCL_CTRL_3 = """\
# Loops: for..in, range(), C-style for, while, break, and continue
total = 0;
for (i = 1; i <= 10; i = i + 1) {
    if (i == 4) {
        continue;
    }
    if (i == 8) {
        break;
    }
    total = total + i;
};

acc = 0;
for (k in range(5)) {
    acc = acc + k;
};

countdown = 3;
while (countdown > 0) {
    cicekli.print(countdown, "");
    countdown = countdown - 1;
};
cicekli.println("go total=" + total, "acc=" + acc);
"""

_CCL_CTRL_4 = """\
# Lists, slicing, negative indexing, dicts, string methods, and math
nums = [30, 10, 40, 20];
nums.append(50);
last = nums.pop();
nums.sort();
nums.reverse();

dev = {
    "name": "Doruk",
    "lang": "CicekliScript"
};

s = "  Cicekli Core  ";
clean = s.trim().to_upper();
root = math.sqrt(144);

cicekli.println(
    nums[1:3].join("-"),
    "last=" + last,
    "tail=" + nums[-1],
    dev.name + ":" + dev["lang"],
    clean,
    "hasCore=" + clean.contains("CORE"),
    "sqrt=" + root
);
"""


SPECS = {
    'cicekliscript88015': (
        'CicekliScript',
        'CicekliScript C11-core dynamic imperative/functional language (mandatory ;, cicekli.print/println, def/deffunction closures, if/elif/else/ternary, for-in/C-style for/while, lists/dicts/strings, math.*, # // /* */ comments) / CPython WASI',
        'https://github.com/drkkahraman/CicekliScript',
        [
            (_CCL_CTRL_1, 'sum=40 fib10= 55 sq6= 36\n'),
            (_CCL_CTRL_2, 'grade=B tag=pass nothing= null\n'),
            (_CCL_CTRL_3, '3 2 1 go total=24 acc=10\n'),
            (_CCL_CTRL_4, '30-20 last=50 tail=10 Doruk:CicekliScript CICEKLI CORE hasCore=true sqrt=12.0\n'),
        ],
        [
            'x = 1\ncicekli.println(x);\n',
            'cicekli.println("unterminated);\n',
            'cicekli.println(missing_var);\n',
            'def add(a, b) { return a + b; };\ncicekli.println(add(1));\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88015a.py', k], tests, ref)
