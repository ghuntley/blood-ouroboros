"""Builder module for Wave 860 Lane 42 (exp86042): 1 distinct executable language (paneerlang)."""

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


def _escape_paneer_str(s):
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
        elif c == '\0':
            out.append('\\0')
        elif o < 32 or o >= 127:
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


def emit_paneerlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PaneerLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'paneer.bol("' + _escape_paneer_str(left) + D + _escape_paneer_str(right) + '");\n'
    return _make_source(raw, prog, 'paneer86042')


wrap = {
    'paneer86042': emit_paneerlang,
}


# --- Positive controls & negative checks ---

_PANEER_CTRL_1 = """\
// Variables, types, and automatic string conversion from README
ye naam: string = "PaneerLang";
ye age: int = 25;
ye pi: float = 3.14;
ye flag: bool = true;
paneer.bol("Hello from " + naam + "!");
paneer.bol(age);
paneer.bol("Pi: " + pi + " Flag: " + flag);
"""

_PANEER_CTRL_2 = """\
// Functions with return, wapas kar, arithmetic, and recursion
func add(a int, b int) int {
    return a + b;
}

func multiply(x int, y int) int {
    wapas kar x * y;
}

func fact(n int) int {
    agar n <= 1 {
        wapas kar 1;
    }
    return n * fact(n - 1);
}

ye res: int = add(multiply(3, 4), fact(5)) / 2;
paneer.bol("res=" + res);
"""

_PANEER_CTRL_3 = """\
// agar/varna conditionals, logical !, and jabtak loop
ye age: int = 19;
agar age >= 18 {
    paneer.bol("adult");
} varna {
    paneer.bol("minor");
}

ye ready: bool = false;
agar !ready {
    ye counter: int = 0;
    jabtak counter < 3 {
        paneer.bol("Count: " + counter);
        counter = counter + 1;
    }
}
"""

_PANEER_CTRL_4 = """\
// Typed arrays, indexing, har...mein iteration, and array formatting
ye numbers: array<int> = [1, 2, 3];
ye names: array<string> = ["Amit", "Alex", "Steve"];
ye first: int = numbers[0];
ye second: string = names[1];
paneer.bol(numbers);
paneer.bol("Pick: " + second + "#" + first);
ye sum: int = 0;
har num mein numbers {
    sum = sum + num;
}
paneer.bol("Sum: " + sum);
"""

SPECS = {
    'paneer86042': (
        'paneerlang',
        'PaneerLang Hindi-keyword statically-typed language (ye, int/float/string/bool/array<T>, func/return/wapas kar, agar/varna, jabtak, har...mein, paneer.bol) / CPython WASI',
        'https://github.com/amitxd75/paneerlang',
        [
            (_PANEER_CTRL_1, 'Hello from PaneerLang!\n25\nPi: 3.14 Flag: true\n'),
            (_PANEER_CTRL_2, 'res=66\n'),
            (_PANEER_CTRL_3, 'adult\nCount: 0\nCount: 1\nCount: 2\n'),
            (_PANEER_CTRL_4, '[1, 2, 3]\nPick: Alex#1\nSum: 6\n'),
        ],
        [
            'ye x: int = 5\npaneer.bol(x);\n',
            'ye x: int = "hello";\n',
            'paneer.bol(missingVar);\n',
            'ye z: int = 10 / 0;\n',
            'paneer.bol("unclosed\n");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86042a.py', k], tests, ref)
