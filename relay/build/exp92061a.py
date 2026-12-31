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


def _encode_hamar_expr(s):
    if not s:
        return ''
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c not in ('"', '\\'):
            buf.append(c)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append(f'chr({o})')
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return ' _ '.join(parts)


def emit_hamar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Hamar wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    chunks = []
    le = _encode_hamar_expr(left)
    if le:
        chunks.append(le)
    chunks.append('"' + D + '"')
    re_ = _encode_hamar_expr(right)
    if re_:
        chunks.append(re_)
    prog = 'olika ' + ' _ '.join(chunks) + '\n'
    return _make_source(raw, prog, 'hamar92061')


wrap = {
    'hamar92061': emit_hamar,
}


_HAMAR_CTRL_1 = """\
// Functions, recursion, conditionals (ko/geni), loops (kala, che..we), and break (hatmka)
opejana fact(n):
    ko n <= 1:
        raka 1
    geni:
        raka n * fact(n - 1)

tareefa sum_until(limit):
    acc = 0
    che i we jorkanumbers(1, 20):
        ko i > limit:
            hatmka
        acc = acc + i
    wapis acc

k = 0
outs = ()
kala k < 4:
    outs.addka(fact(k + 2))
    k = k + 1

olika fact(5)
dikhao sum_until(6)
olika outs
"""

_HAMAR_CTRL_2 = """\
# Arrays, dictionaries, membership (we), and math/statistical built-ins
nums = (2, 4, 4, 5, 7)
nums.addka(8)
info = {"name": "Ali", "age": 25}
info["city"] = "Peshawar"

ko "name" we info:
    olika info["name"] _ ":" _ info["city"]

olika oshmara(nums)
olika jamaka(nums)
olika mean(nums)
olika median(nums)
olika mode(nums)
olika gcd(24, 18)
olika lcm(12, 18)
olika round(gamma(5))
"""

_HAMAR_CTRL_3 = """\
/* Pashto/Urdu word operators, boolean logic, string methods, and conversions */
a = 10 jama 5
b = a manfi 3
c = b zarab 4
d = c takseem 6
e = 17 takseembaki 5

agar (e == 2) aur (d > 5) aur (nahi (a < 0)):
    olika "arith=" _ a _ "," _ d _ "," _ e
warna:
    olika "fail"

text = "Hello, World!"
olika text.bada()
olika text.chota()
olika text.badlo("World", "Hamar")
olika text.pedaka("World")
olika text.slice(0, 5)
olika text.ulta()
olika text.length()
olika "-".yozaika(text.bichar(", "))
olika ord("A") _ ":" _ chr(66) _ ":" _ bin(42) _ ":" _ hex(42) _ ":" _ type(text)
"""

_HAMAR_CTRL_4 = """\
// Higher-order map, linspace, escapes, single quotes, and variable deletion (oseza)
opejana square(x):
    raka x * x

arr = (1, 2, 3, 4)
olika map(square, arr)
olika linspace(0, 1, 4)
olika 'line1\\nline2\\t"quoted"'

temp_var = 99
olika temp_var
oseza("temp_var")
"""


SPECS = {
    'hamar92061': (
        'hamar',
        'Hamar Pashto/Urdu-keyword imperative & scientific scripting language (ko/agar/geni/warna, kala, che..we, opejana/tareefa, raka/wapis, _ concat, arrays(), dicts{}, math/stats, chr/ord, olika/dikhao) / CPython WASI',
        'https://github.com/nasirxo/hamar',
        [
            (_HAMAR_CTRL_1, '120\n21\n(2, 6, 24, 120)\n'),
            (_HAMAR_CTRL_2, 'Ali:Peshawar\n6\n30\n5.0\n4.5\n4\n6\n36\n24\n'),
            (
                _HAMAR_CTRL_3,
                'arith=15,8,2\nHELLO, WORLD!\nhello, world!\nHello, Hamar!\n7\nHello\n!dlroW ,olleH\n13\nHello-World!\n65:B:0b101010:0x2A:string\n',
            ),
            (_HAMAR_CTRL_4, '(1, 4, 9, 16)\n(0.0, 0.25, 0.5, 0.75)\nline1\nline2\t"quoted"\n99\n'),
        ],
        [
            'x = 42\noseza("x")\nolika x\n',
            'olika 10 / 0\n',
            'olika "unterminated\n',
            'olika "abc" + 5\n',
            'ko 1 > 0\n    olika 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {
    k: {
        'name': name,
        'desc': desc,
        'ref': ref,
        'vm': 'python',
        'args': ['-B', '/tools/exp92061a.py', k],
    }
    for k, (name, desc, ref, _, _) in SPECS.items()
}
tools = ['exp92061a.py', 'lang_hamar.py']


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92061a.py', k], tests, ref)
