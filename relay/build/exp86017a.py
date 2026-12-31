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


def emit_kirbosmash(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('KirboSmash wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'kirbo86017')


wrap = {
    'kirbo86017': emit_kirbosmash,
}


_KIRBO_CTRL_1 = """\
# Variables, inline assignment expression, and ifyo/butpoyo/elseyo
letyo total = 5 + letyo a = 6
say total
say a
ifyo a == 6 andpo nopo false thenpo
    ifyo total > 20 thenpo
        say "big"
    butpoyo total == 11 orpo false thenpo
        say "exact"
    elseyo
        say "other"
    over
over
say ifyo a < 10 thenpo "lt10" elseyo "ge10"
"""

_KIRBO_CTRL_2 = """\
# foryo / stepo / whileyo / cmon / die loops
letyo sum = 0
foryo i = 1 po 10 stepo 2 thenpo
    ifyo i == 5 thenpo
        cmon
    over
    letyo sum = sum + i
over
letyo k = 1
whileyo k < 100 thenpo
    ifyo k == 4 thenpo
        die
    over
    letyo sum = sum + k
    letyo k = k + 1
over
say sum
"""

_KIRBO_CTRL_3 = """\
# power user functions, recursion, getpo, is_power, and say_ret
power add_one{x} -> x + 1
power fact{n} thenpo
    ifyo n <= 1 thenpo
        getpo 1
    over
    getpo n * fact{n - 1}
over
say is_power{"fact"}
say is_power{"nope"}
letyo v = say_ret{fact{5} + add_one{2}}
say v * 2
"""

_KIRBO_CTRL_4 = """\
# Lists, join, explode, stretch, len, type checks, and math_pi
letyo xs = [1, 2]
join{xs, 3}
letyo popped = explode{xs}
stretch{xs, [4, 5]}
say xs
say popped
say len{xs}
say is_numpo{5}
say is_stringpo{"kirby"}
say is_listpo{xs}
say math_pi > 3.14 andpo math_pi < 3.15
"""


SPECS = {
    'kirbo86017': (
        'KirboSmash',
        'KirboSmash Kirby-themed interpreted language (letyo, ifyo/butpoyo/elseyo/over, foryo/po/stepo, whileyo, power/getpo, say/say_ret, {}/() calls) / CPython WASI',
        'https://github.com/ShinyACash/KirboSmash',
        [
            (_KIRBO_CTRL_1, '11\n6\nexact\nlt10\n'),
            (_KIRBO_CTRL_2, '26\n'),
            (_KIRBO_CTRL_3, 'true\nfalse\n123\n246\n'),
            (_KIRBO_CTRL_4, '[1, 2, 4, 5]\n3\n4\ntrue\ntrue\ntrue\ntrue\n'),
        ],
        [
            'say missing_var\n',
            'ifyo true thenpo\n    say 1\n',
            'say "kirby" - 3\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86017a.py', k], tests, ref)
