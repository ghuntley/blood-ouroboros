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


def _emit_bytes(s):
    return ''.join(f';{ord(c)}:.' for c in s)


def emit_rabbit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    head = _emit_bytes(left) + '>'
    tail = '{.0}}{{[.0:.>]}' + _emit_bytes(right) + ';0!!'
    # Solve bit-offset X = 8 * (non-'.' chars before D)
    x = 0
    for _ in range(6):
        prefix = head + str(x) + tail
        cells = sum(1 for ch in prefix if ch != '.')
        x = cells * 8
    prefix = head + str(x) + tail
    assert sum(1 for ch in prefix if ch != '.') * 8 == x
    prog = prefix + D
    return _make_source(raw, prog, 'rabbit83023')


wrap = {
    'rabbit83023': emit_rabbit,
}


# --- Positive controls & negative checks ---

# Control 1: Self-referential source-on-bitgrid HelloWorld from README
_RABBIT_CTRL_1 = 'HelloWorldH[:.>]'

# Control 2: Multi-caret counted loop computing Fibonacci sequence
_RABBIT_CTRL_2 = '1$>;1$>;32$>;3(\\1:\\3:.\\1+\\2+\\1+\\2:\\3:.\\2+\\1+\\2+\\0)'

# Control 3: Cyclic arithmetic, inc/dec, copy, conditionals ({}/}{), env queries (?w/?a), and ;0!! halt
_RABBIT_CTRL_3 = (
    '*.6*.7*:\x27:,:'
    ';32:.?w:;32:.?a:'
    ';32:.;7{;7}};89:.{{;78:.}'
    ';7{;8}};89:.{{;78:.}'
    ';0!!IGNORED_AFTER_HALT'
)

# Control 4: Wrapper round-trip with escaped control/punctuation bytes and contiguous table
_RABBIT_CTRL_4 = emit_rabbit('A\'\\"\\a\n__INSERT_TABLE__\nZ\t!\n').replace(D, 'hi42')


SPECS = {
    'rabbit83023': (
        'Rabbit',
        'Rabbit~ 2D bitgrid esolang with carets, configurable readhead, execution tracks, cyclic ops, loops/conditionals, and env queries / CPython WASI',
        'https://github.com/Ghilt/Rabbit',
        [
            (_RABBIT_CTRL_1, 'HelloWorld'),
            (_RABBIT_CTRL_2, '1 1 2 3 5 8 '),
            (_RABBIT_CTRL_3, '424342 8 1 YN'),
            (_RABBIT_CTRL_4, 'A\'\\"\\a\nhi42\nZ\t!\n'),
        ],
        [
            '\\5',
            ';10$>;0\\1/\\0/\\1/',
            '1[',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83023a.py', k], tests, ref)
