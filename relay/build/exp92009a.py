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


def emit_aylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('aylang print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'aylang92009')


wrap = {
    'aylang92009': emit_aylang,
}


_AYLANG_CTRL_1 = """\
// Example from aylang README: arithmetic, recursive closure, print
let x = 2 + 3 * 4;
print("x is", x);

let fact = fn(n) {
  if (n < 2) {
    return 1;
  }
  return n * fact(n - 1);
};
print("5! =", fact(5));
"""

_AYLANG_CTRL_2 = """\
// Closures, outer rebinding (=), while loops, if/else if/else, truthiness (0 is true)
let makeCounter = fn(start) {
  let c = start;
  return fn(step) {
    c = c + step;
    return c;
  };
};
let inc = makeCounter(10);
print(inc(2), inc(5));

let i = 0;
let acc = 0;
while (i < 5) {
  if (i == 0) {
    acc = acc + 100;
  } else if (i % 2 == 0) {
    acc = acc + i;
  } else {
    acc = acc + 1;
  }
  i = i + 1;
}
if (0) {
  print("zero-truthy", acc);
} else {
  print("unreachable");
}
"""

_AYLANG_CTRL_3 = """\
// Arrays, hash maps (1 == true key equality), concatenation, len/push/set/has
let nums = [1, 2, 3];
let pushed = push(nums, 4);
let combined = nums + [5, 6];
combined[0] = 9;
print(pushed, len(nums), nums[0], combined[0], len(combined));

let ages = {"a": 1, 1: "one", true: "yes"};
set(ages, "sam", 42);
ages["a"] = 7;
print(ages["a"], ages[1], ages[true], has(ages, "sam"), has(ages, "missing"), len(ages));
"""

_AYLANG_CTRL_4 = """\
// Short-circuit &&/||, float remainder (-7 % 2 == -1), uninitialized let (null), chained =
let a;
let b = 0;
let c = 0;
let bump = fn() {
  b = b + 1;
  return true;
};
let ok1 = false && bump();
let ok2 = true || bump();
let ok3 = !null && (0 || false);
let x = c = 15;
print(a, ok1, ok2, ok3, b, x, c, -7 % 2, "hi " + "ay");
"""


SPECS = {
    'aylang92009': (
        'aylang',
        'aylang dynamically-typed language (Pratt precedence, let/=/if/else if/while/return, fn closures, arrays, hash maps, len/push/set/has/print) / CPython WASI',
        'https://github.com/AYGA2K/aylang',
        [
            (_AYLANG_CTRL_1, 'x is 14\n5! = 120\n'),
            (_AYLANG_CTRL_2, '12 17\nzero-truthy 108\n'),
            (_AYLANG_CTRL_3, '4 4 1 9 6\n7 yes yes true false 3\n'),
            (_AYLANG_CTRL_4, 'null false true true 0 15 15 -1 hi ay\n'),
        ],
        [
            'let x = 1;\nprint(missing_var);\n',
            'let m = {"a": 1};\nprint(m["missing"]);\n',
            'let m = {[1, 2]: 3};\nprint(m);\n',
            'let x = 1 / 0;\nprint(x);\n',
            'let x = 1 + "a";\nprint(x);\n',
            'let x = ;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92009a.py', k], tests, ref)
