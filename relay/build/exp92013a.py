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


def _escape_merror(s):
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
        elif 32 <= o <= 126:
            out.append(c)
        else:
            raise ValueError(f'Unsupported byte in Merror string literal: {o!r}')
    return ''.join(out)


def _escape_loxic(s):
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
        elif 32 <= o <= 126:
            out.append(c)
        else:
            raise ValueError(f'Unsupported byte in Loxic string literal: {o!r}')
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


def emit_merror(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Merror wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'tnirp("' + _escape_merror(left) + D + _escape_merror(right) + '");\n'
    return _make_source(raw, prog, 'merror92013')


def emit_loxic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Loxic wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_loxic(left) + D + _escape_loxic(right) + '");\n'
    return _make_source(raw, prog, 'loxic92013')


wrap = {
    'merror92013': emit_merror,
    'loxic92013': emit_loxic,
}


_MERROR_CTRL_1 = """\
# Functions, recursion, and if/file/esle
fed classify(n) {
    fi n > 0 {
        nruter "positive";
    } file n < 0 {
        nruter "negative";
    } esle {
        nruter "zero";
    }
}

fed fact(n) {
    fi n <= 1 {
        nruter 1;
    }
    nruter n * fact(n - 1);
}

tnirp(classify(-5), classify(0), classify(9));
tnirp("5! =", rts(fact(5)));
"""

_MERROR_CTRL_2 = """\
# Loops: elihw with kaerb/eunitnoc and rof/ni/egnar
total = 0;
i = 0;
elihw i < 10 {
    i += 1;
    fi i % 2 == 0 {
        eunitnoc;
    }
    fi i > 7 {
        kaerb;
    }
    total += i;
}
tnirp("odd<=7:", rts(total));

acc = 0;
rof k ni egnar(1, 6, 2) {
    acc += k * k;
}
tnirp("sumsq:", rts(acc));
"""

_MERROR_CTRL_3 = r"""# Arithmetic precedence, booleans, lists, and epyt/nel
x = 2 + 3 * 2 ** 3;
flag = (x > 20) dna (ton eslaF) ro eslaF;
nums = tsil([10, 20, 30, 40]);
tnirp(rts(x), rts(flag), rts(nel(nums)), epyt(nums));
tnirp("tab:\ta\nquote:\"hi\"");
"""

_MERROR_CTRL_4 = """\
# Nested blocks and default enoN return
fed doNothing() {
}

fed check(x, y) {
    fi x > 0 {
        elihw y > 0 {
            fi x == y {
                nruter eurT;
            }
            y -= 1;
        }
    }
    nruter eslaF;
}

tnirp(rts(doNothing()), rts(check(3, 5)), rts(check(6, 4)));
"""

_LOXIC_CTRL_1 = """\
// Functions, shorthand =>, pipelines, and pattern matching
fn square(n) => n * n;

fn describe(n) {
    return match n {
        0 => "zero",
        1 | 2 | 3 => "small",
        v => "number: " + to_string(v),
    };
}

let piped = 5 |> square;
println("piped=" + piped);
println(describe(0), describe(2), describe(9));
"""

_LOXIC_CTRL_2 = """\
// Mutability, closures, while/for/range, break/continue
fn make_counter() {
    let mut count = 0;
    return fn() {
        count = count + 1;
        return count;
    };
}

let next = make_counter();
println(next(), next(), next());

let mut sum = 0;
for i in 0..8 {
    if i == 3 { continue; }
    if i == 6 { break; }
    sum = sum + i;
}
println("sum:", sum);
"""

_LOXIC_CTRL_3 = """\
// Arrays, maps, shorthand map, and string builtins
let mut arr = [1, 2, 3];
arr[0] = 100;
let arr2 = push(arr, 4);
let name = "Loxic";
let age = 25;
let user = { name, age };
user.role = "lang";
println(join(reverse(slice(arr2, 0, 3)), "-"));
println(f"{user.name}:{user.age}:{user.role}");
println(to_upper(trim("  ok  ")), len(keys(user)));
"""

_LOXIC_CTRL_4 = """\
// Recursion, universal coercion, and match null/wildcard
fn fib(n) {
    if n < 2 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn check_val(v) {
    => match v {
        null => "nothing",
        _ => "something:" + v,
    };
}

println("fib7=" + fib(7), check_val(null), check_val(42));
"""


SPECS = {
    'merror92013': (
        'Merror',
        'Merror Script braced/semicolon reversed-keyword language (fed/nruter, fi/file/esle, elihw/kaerb/eunitnoc, rof..ni..egnar, dna/ro/ton, tnirp) / CPython WASI',
        'https://github.com/mariam-29/Merror',
        [
            (_MERROR_CTRL_1, 'negative zero positive\n5! = 120\n'),
            (_MERROR_CTRL_2, 'odd<=7: 16\nsumsq: 35\n'),
            (_MERROR_CTRL_3, '26 eurT 4 tsil\ntab:\ta\nquote:"hi"\n'),
            (_MERROR_CTRL_4, 'enoN eurT eslaF\n'),
        ],
        [
            'y += 1;\n',
            'fi 0 < 5 < 10 { tnirp("bad"); }\n',
            'nruter 1;\n',
        ],
    ),
    'loxic92013': (
        'Loxic',
        'Loxic modern scripting language (let/let mut, fn/=>, closures, match, |> pipeline, .. ranges, arrays/maps, f-strings, print/println) / CPython WASI',
        'https://github.com/Alokh-01/Loxic',
        [
            (_LOXIC_CTRL_1, 'piped=25\nzero small number: 9\n'),
            (_LOXIC_CTRL_2, '1 2 3\nsum: 12\n'),
            (_LOXIC_CTRL_3, '3-2-100\nLoxic:25:lang\nOK 3\n'),
            (_LOXIC_CTRL_4, 'fib7=13 nothing something:42\n'),
        ],
        [
            'let x = 10;\nx = 20;\nprintln(x);\n',
            'println(missing_symbol);\n',
            'panic("boom");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92013a.py', k], tests, ref)
