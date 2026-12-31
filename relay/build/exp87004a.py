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


def _escape_blackrose(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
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


def emit_blackrose(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('BlackRose write/yap wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'write("' + _escape_blackrose(left) + D + _escape_blackrose(right) + '")\n'
    return _make_source(raw, prog, 'blackrose87004')


wrap = {
    'blackrose87004': emit_blackrose,
}


# --- Positive controls & negative checks ---

_BLACKROSE_CTRL_1 = """\
// README example style: create, write (X Y), bet/betagain/badcall, stroke
create X = "Y is equal to "
create Y = 3
write (X Y)

bet (Y < 5)
{
    yap ("lt5")
}
betagain (Y > 5)
{
    write ("gt5")
}
badcall
{
    yap (Y)
}

stroke (create I = 0; I <= Y; I++)
{
    write ("I=" I)
}
"""

_BLACKROSE_CTRL_2 = """\
// Recursion (cook/spit), edge loop, bruh/grind, and compound assignments
cook fact(n) {
    bet (n <= 1) {
        spit 1
    }
    spit n * fact(n - 1)
}

create acc = 0
create k = 0
edge (k < 6) {
    k++
    bet (k == 3) {
        grind
    }
    bet (k == 5) {
        bruh
    }
    acc += k
}

create v = 20
v -= 4
v *= 2
v /= 4
write ("fact=" fact(5) " acc=" acc " v=" v)
"""

_BLACKROSE_CTRL_3 = """\
// slay..edge (do-while), chat/if/well (switch), booleans W/L, null, logical ops
create n = 0
slay {
    n++
} edge (n < 2)

create flag = W
bet (!L && (flag || L)) {
    chat (n) {
        if 1:
            yap ("one")
            bruh
        if 2:
            yap ("two")
            bruh
        well:
            yap ("other")
    }
}
create empty = null
bet (empty == null && flag != L) {
    write ("ok:" empty)
}
"""

_BLACKROSE_CTRL_4 = """\
// Arrays, floats, negative numbers, and string escape sequences
create mix = [1, "text", W, -2.5]
mix[0] = mix[0] + 4
write ("arr=" mix[0] ":" mix[1] ":" mix[3])
write ("esc=\\"a\\tb\\\\c\\'\\nend")
"""


SPECS = {
    'blackrose87004': (
        'BlackRose',
        'BlackRose imperative/structured TypeScript-inspired language (create, write/yap, stroke, bet/betagain/badcall, edge, slay, bruh/grind, cook/spit, chat/if/well, W/L, null, arrays, // comments) / CPython WASI',
        'https://github.com/Kashigu/BlackRose',
        [
            (_BLACKROSE_CTRL_1, 'Y is equal to 3\nlt5\nI=0\nI=1\nI=2\nI=3\n'),
            (_BLACKROSE_CTRL_2, 'fact=120 acc=7 v=8\n'),
            (_BLACKROSE_CTRL_3, 'two\nok:null\n'),
            (_BLACKROSE_CTRL_4, 'arr=5:text:-2.5\nesc="a\tb\\c\'\nend\n'),
        ],
        [
            'write(undeclared_var)\n',
            'create x = 10 / 0\nwrite(x)\n',
            'create s = "unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87004a.py', k], tests, ref)
