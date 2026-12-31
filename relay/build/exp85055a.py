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


def emit_lollipop(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" dump_s\n'
    return _make_source(raw, prog, 'lollipop85055')


def emit_ladybug(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ladybug-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ladybug85055')


def emit_cria(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cria wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'radinho("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'cria85055')


wrap = {
    'lollipop85055': emit_lollipop,
    'ladybug85055': emit_ladybug,
    'cria85055': emit_cria,
}


# --- Positive controls & negative checks ---

_LOLLIPOP_CTRL_1 = """\
// Basic arithmetic, string dump, and conditional branching
68 1 + #
10 dump_c
500 80 - 420 = if
  69 #
else
  420 #
endif
10 dump_c
"""

_LOLLIPOP_CTRL_2 = """\
// Loop with dup, comparison, and character dump
1
while dup 5 <= do
  dup dump
  10 dump_c
  1 +
endwhile
drop
"done\\n" dump_s
"""

_LOLLIPOP_CTRL_3 = """\
// Stack manipulation (twodup, swap, over) and bitwise/modulo ops
12 5 twodup mod #
":" dump_s
+ #
":" dump_s
3 8 swap over swap - #
":" dump_s
drop
1 4 shl 3 or #
"""

_LOLLIPOP_CTRL_4 = """\
// Runtime memory allocation, store8/load8, and nested branches
mem 65 store8
mem 1 + 66 store8
mem load8 dump_c
mem 1 + load8 dump_c
3 7 <= if
  2 2 * 10 = if
    "bad" dump_s
  else
    "ok\\n" dump_s
  endif
endif
"""

_LADYBUG_CTRL_1 = """\
function fib(x) {
    if (x > 2)
        return fib(x - 1) + fib(x - 2);
    return 1;
}
print(fib(8));
"""

_LADYBUG_CTRL_2 = """\
x = 10;
sum = 0;
while (x > 0) {
    if (x % 2 == 0) {
        sum += x * 2;
    } else if (x == 5) {
        sum += 100;
    } else {
        sum += x;
    }
    x -= 1;
}
print("sum=" + sum);
"""

_LADYBUG_CTRL_3 = """\
a = 3;
b = 7;
if ((a < b && !(a == 0)) || b == 99) {
    msg = 'ok';
    msg += ':' + (-a + b * 2);
    print(msg);
} else {
    print("fail");
}
"""

_LADYBUG_CTRL_4 = """\
function makeScale(k, base) {
    k *= 3;
    return k + base;
}
res = makeScale(4, 5);
res /= 1;
res %= 12;
print("rem=" + res);
"""

_CRIA_CTRL_1 = """\
pegaVisao factorial(n: number): number {
    qualfoi? (== n 1) {
        tomali 1;
    }
    tomali (* n factorial(- n 1));
}
cria out = factorial(6);
radinho(out);
"""

_CRIA_CTRL_2 = """\
pegaVisao add(x: number, y: number): number {
    tomali (+ x y);
}
pegaVisao test(f: (number, number) => number, x: number, y: number): number {
    tomali f(x, y);
}
cria result = test(add, 19, 23);
radinho(result);
"""

_CRIA_CTRL_3 = """\
cria tag = "sum";
cria total = (+ 10 20 12);
qualfoi? (&& (> total 30) (! false)) {
    radinho((+ tag "=" total));
}
"""

_CRIA_CTRL_4 = """\
pegaVisao fib(n: number): number {
    qualfoi? (<= n 1) {
        tomali n;
    }
    tomali (+ fib(- n 1) fib(- n 2));
}
cria v = fib(7);
radinho(v);
"""


SPECS = {
    'lollipop85055': (
        'lollipop-lang',
        'Lollipop stack-based Turing-complete language (#/dump/dump_c/dump_s, arithmetic/bitwise, dup/twodup/drop/swap/over, mem/store/load, if/else/endif, while/do/endwhile) / CPython WASI',
        'https://github.com/Abhinavpatel00/lollipop-lang',
        [
            (_LOLLIPOP_CTRL_1, '69\n69\n'),
            (_LOLLIPOP_CTRL_2, '1\n2\n3\n4\n5\ndone\n'),
            (_LOLLIPOP_CTRL_3, '2:17:5:19'),
            (_LOLLIPOP_CTRL_4, 'ABok\n'),
        ],
        [
            '10 20 + if 1 #\n',
            '+\n',
            '10 unknown_word\n',
        ],
    ),
    'ladybug85055': (
        'ladybug-lang',
        'Ladybug-lang JS-like dynamically typed language (=,+,-,*,/,%,&&,||,!,if/else,while,function/return,print) / CPython WASI',
        'https://github.com/dirckvdende/ladybug-lang',
        [
            (_LADYBUG_CTRL_1, '21\n'),
            (_LADYBUG_CTRL_2, 'sum=180\n'),
            (_LADYBUG_CTRL_3, 'ok:11\n'),
            (_LADYBUG_CTRL_4, 'rem=5\n'),
        ],
        [
            'print(missing_var);\n',
            'x = 5\n',
            '// comments not allowed\nprint(1);\n',
        ],
    ),
    'cria85055': (
        'Cria',
        'Cria compiled language with Lisp-style prefix ops and JS-style functions (cria, pegaVisao, tomali, qualfoi?, radinho, higher-order functions) / CPython WASI',
        'https://github.com/KindaSloth/Cria',
        [
            (_CRIA_CTRL_1, '720\n'),
            (_CRIA_CTRL_2, '42\n'),
            (_CRIA_CTRL_3, 'sum=42\n'),
            (_CRIA_CTRL_4, '13\n'),
        ],
        [
            'radinho(undeclared_var);\n',
            'pegaVisao broken(x: number): number { tomali (+ x 1)\n',
            'cria 123 = 5;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85055a.py', k], tests, ref)
