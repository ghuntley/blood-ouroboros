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


def emit_nobu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('nobu-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'nobu89023')


wrap = {
    'nobu89023': emit_nobu,
}


_NOBU_CTRL_1 = """\
# Variables, types, operators, and when/elsewise
store name = "Nobu"
store age = 16
store ratio = 1.5
store ready = true
store missing = nil

say("Hello", name)
say("Score:", 2 + 3 * 4, ratio + 0.5)
say(10 > 4 && 3 != 0, ready and not false, missing == nil)

when (age >= 18) {
    say("Adult")
} elsewise {
    say("Under 18")
}
"""

_NOBU_CTRL_2 = """\
# Loops, break/continue, arrays, and size()
store count = 0
store sum = 0
loop (count < 6) {
    count += 1
    when (count == 3) {
        continue
    }
    when (count == 5) {
        break
    }
    sum += count
}
say("sum:", sum)

store colors = ["red", "green", "blue"]
say(colors[0], colors[2], size(colors))
each item in [4, 8, 12] {
    say(item)
}
"""

_NOBU_CTRL_3 = """\
# Objects (thing) and functions (task / send)
store user = thing {
    name: "Nobu",
    age: 16
}
say(user.name, size(user))

task fib(n) {
    when (n <= 1) {
        send n
    }
    send fib(n - 1) + fib(n - 2)
}

task make_adder(base) {
    task add(x) {
        send base + x
    }
    send add
}

store plus10 = make_adder(10)
say(fib(7), plus10(32))
"""

_NOBU_CTRL_4 = """\
# Built-in helpers: size, text, number, and elsewise when
store raw = "42"
store n = number(raw) + number("1.5")
say(text(n), size("nobu"))

each v in [-1, 0, 7] {
    when (v < 0) {
        say("neg")
    } elsewise when (v == 0) {
        say("zero")
    } elsewise {
        say("pos:" + text(v))
    }
}
"""


SPECS = {
    'nobu89023': (
        'nobu-lang',
        'Nobu custom scripting language (store variables, int/decimal/string/bool/nil, arithmetic/logic, when/elsewise, loop, each..in, break/continue, arrays, thing objects, task/send functions, size/text/number, say) / CPython WASI',
        'https://github.com/sillynobu/nobu-lang',
        [
            (_NOBU_CTRL_1, 'Hello Nobu\nScore: 14 2.0\ntrue true true\nUnder 18\n'),
            (_NOBU_CTRL_2, 'sum: 7\nred blue 3\n4\n8\n12\n'),
            (_NOBU_CTRL_3, 'Nobu 2\n13 42\n'),
            (_NOBU_CTRL_4, '43.5 4\nneg\nzero\npos:7\n'),
        ],
        [
            'say(missing_var)\n',
            'store xs = [1, 2]\nsay(xs[5])\n',
            'store xs = [1, 2]\nxs[0] = 9\n',
            'break\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89023a.py', k], tests, ref)
