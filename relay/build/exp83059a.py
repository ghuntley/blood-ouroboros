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


def emit_mani(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Mani wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'mani83059')


wrap = {
    'mani83059': emit_mani,
}


# --- Positive controls & negative checks ---

_MANI_CTRL_1 = """\
# "arrays";

class Vector {
    Vector(a, b, c) {
        this.x = a;
        this.y = b;
        this.z = c;
    }

    get() {
        return [this.x, this.y, this.z];
    }

    add(v) {
        if (v is "list") {
            return Vector(this.x+v.at(0), this.y+v.at(1), this.z+v.at(2));
        } else if (v is "number") {
            return Vector(this.x + v, this.y + v, this.z + v);
        } else if (v is "vector") {
            return Vector(this.x + v.x, this.y + v.y, this.z + v.z);
        }
        return nil;
    }

    show() {
        return "[" + this.x + "," + this.y +"," + this.z + "]";
    }
}

let v1 = Vector(1, 2, 3);
let v2 = Vector(4, 5, 6);
let v3 = v1 + v2;

say v1 + " + " + v2 + " = " + v3;
say (v1 + 10).get();
say v1 + [10, 20, 30];
"""

_MANI_CTRL_2 = """\
# Recursive Fibonacci and lexical closures
fn make_adder(base) {
    fn add(x) {
        return base + x;
    }
    return add;
}

fn fib(n) {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

let add7 = make_adder(7);
say "fib10=" + fib(10) + ",add=" + add7(35);
"""

_MANI_CTRL_3 = """\
# Loops (while, for, break, continue) and GCD
let acc = 0;
for (let i = 1; i <= 10; i = i + 1) {
    if (i % 2 == 0) {
        continue;
    }
    if (i > 7) {
        break;
    }
    acc = acc + i;
}

let a = 84;
let b = 30;
while (b != 0) {
    let t = a % b;
    a = b;
    b = t;
}
say "odd_sum=" + acc + ",gcd=" + a;
"""

_MANI_CTRL_4 = """\
# Type checks (`is`), list indexing, boolean short-circuiting, and lexical shadowing
let items = [42, "ok", true, nil];
let kinds = "";
for (let i = 0; i < items.size(); i = i + 1) {
    let v = items.at(i);
    if (v is "number") {
        kinds = kinds + "N";
    } else if (v is "string") {
        kinds = kinds + "S";
    } else if (v is "boolean") {
        kinds = kinds + "B";
    } else if (v is "nil") {
        kinds = kinds + "Z";
    }
}

let x = 100;
{
    let x = 23;
    say kinds + ":" + x;
}
say x;
"""


SPECS = {
    'mani83059': (
        'Mani',
        'Máni imperative/OOP language (class/methods/this/operator overloading/let/lists/if-else/while/for/is/say) / CPython WASI',
        'https://github.com/mani-language/Mani',
        [
            (_MANI_CTRL_1, '[1,2,3] + [4,5,6] = [5,7,9]\n[11, 12, 13]\n[11,22,33]\n'),
            (_MANI_CTRL_2, 'fib10=55,add=42\n'),
            (_MANI_CTRL_3, 'odd_sum=16,gcd=6\n'),
            (_MANI_CTRL_4, 'NSBZ:23\n100\n'),
        ],
        [
            'say unknown_var;\n',
            'let x = 1\nsay x;\n',
            'say 10 / 0;\n',
            'let xs = [1, 2];\nsay xs.at(5);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83059a.py', k], tests, ref)
