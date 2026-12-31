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


def _escape_sikhar_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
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


def emit_sikhar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('sikhar wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'dekha "' + _escape_sikhar_double(left) + D + _escape_sikhar_double(right) + '"\n'
    return _make_source(raw, prog, 'sikhar89003')


wrap = {
    'sikhar89003': emit_sikhar,
}


_SIKHAR_CTRL_1 = """\
# Hello, variables, constants, conditionals, and loops
rakha sandesh = "Namaste, Sansar!"
dekha sandesh

sthayi limit = 5
rakha marks = 85
yadi marks >= 90 {
    dekha "Grade: A"
} athawa marks >= 80 {
    dekha "Grade: B"
} natra {
    dekha "Grade: C"
}

rakha i = 1
jaba i <= 3 {
    dekha i
    badla i = i + 1
}

ko_lagi x ma [1, 2, 3, 4, 5] {
    yadi x == 2 {
        jaari
    }
    yadi x == 4 {
        rok
    }
    dekha x
}
"""

_SIKHAR_CTRL_2 = """\
kaam jod(a, b) {
    farka a + b
}

kaam factorial(n) {
    yadi n <= 1 {
        farka 1
    }
    farka n * factorial(n - 1)
}

rakha numbers = [10, 20, 30]
badla numbers[1] = 99
jod_suchi(numbers, 40)
dekha numbers[0]
dekha numbers[1]
dekha lamba(numbers)

rakha user = {
    "name": "Manoj",
    "role": "Engineer"
}
badla user["city"] = "Kathmandu"
dekha user["name"]
dekha user["city"]

jaach jod(15, 25) == 40, "Math sanity check"
dekha factorial(5)
"""

_SIKHAR_CTRL_3 = """\
aayaat std.math
aayaat std.text

koshish {
    fal "Something went wrong"
} samata error {
    dekha "Caught: " + error
}

rakha user = "Manoj"
rakha score = 95
dekha "Player {user} scored {score + 5} points!"
dekha "Format: \\{not_interpolated\\}"

dekha math.sqrt(64)
dekha text.thulo("sikhar")
jaach text.contains("hello world", "world")
"""

_SIKHAR_CTRL_4 = """\
kaam make_adder(base) {
    farka kaam(x) {
        farka base + x
    }
}

rakha add10 = make_adder(10)
dekha add10(7)

rakha flag = sacho
rakha off = jutho
rakha empty = khali
yadi flag && !off && empty == khali {
    dekha "logic-ok"
}
"""


SPECS = {
    'sikhar89003': (
        'sikhar',
        'Sikhar Nepali-keyword imperative/functional language (rakha/badla/sthayi, dekha, yadi/athawa/natra, jaba, ko_lagi..ma, rok/jaari, kaam/farka, koshish/samata/fal, jaach, std.math/std.text, {expr} interpolation) / CPython WASI',
        'https://github.com/Manoj-2222/sikhar',
        [
            (_SIKHAR_CTRL_1, 'Namaste, Sansar!\nGrade: B\n1\n2\n3\n1\n3\n'),
            (_SIKHAR_CTRL_2, '10\n99\n4\nManoj\nKathmandu\n120\n'),
            (_SIKHAR_CTRL_3, 'Caught: Something went wrong\nPlayer Manoj scored 100 points!\nFormat: {not_interpolated}\n8.0\nSIKHAR\n'),
            (_SIKHAR_CTRL_4, '17\nlogic-ok\n'),
        ],
        [
            'sthayi pi = 3.14\nbadla pi = 3.0\ndekha pi\n',
            'jaach 10 + 20 == 99, "bad math"\ndekha "unreachable"\n',
            'fal "boom"\ndekha "unreachable"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89003a.py', k], tests, ref)
