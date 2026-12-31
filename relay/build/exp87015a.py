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


def emit_cinelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cinelang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'ALL IS WELL, "' + _escape_c_double(left) + D + _escape_c_double(right) + '".\n'
    return _make_source(raw, prog, 'cinelang87015')


wrap = {
    'cinelang87015': emit_cinelang,
}


# --- Positive controls & negative checks ---

_CINE_CTRL_1 = """\
DIRECTOR NOTE: Factorial, prefix arithmetic, constants, and reassignment.
SUPERSTAR, Title, "Superstar".
I AM BACK, Hero, "Guest".
TAKE THIS, Hero, Title.
ALL IS WELL, "Vanakkam,", Hero, "!".

ENTRY, Factorial, [n].
    IF YOU HAVE GUTS, n <= 1.
        COMEBACK, 1.
    THE END.
    COMEBACK, DOUBLE MASS, n, ACTION, Factorial, [FLASHBACK, n, 1].
THE END.

I AM BACK, calc, SHARE THE COLLECTION, BLOCKBUSTER, 10, 8, 3.
ALL IS WELL, "5! =", ACTION, Factorial, [5], "calc=", calc.
"""

_CINE_CTRL_2 = """\
DIRECTOR NOTE: Conditionals, logic operators, arrays, and lexical scoping.
I AM BACK, score, 75.
I AM BACK, passed, true.
I AM BACK, bonus, 10.
I AM BACK, squad, [10, 20, 30].

IF YOU HAVE GUTS, score >= 90 AND passed.
    ALL IS WELL, "grade=A".
OTHERWISE IF, score >= 70 AND NOT false OR bonus > 50.
    I AM BACK, bonus, 99.
    ALL IS WELL, "grade=B", "inner=", bonus, "elem=", squad[1].
OTHERWISE.
    ALL IS WELL, "grade=C".
THE END.

ALL IS WELL, "outer=", bonus.
"""

_CINE_CTRL_3 = """\
DIRECTOR NOTE: Counted loop and while-style loop with CUT and NEXT SCENE.
I AM BACK, total, 0.
I AM WAITING, i, FROM, 1, TO, 8.
    IF YOU HAVE GUTS, i == 3.
        NEXT SCENE.
    THE END.
    IF YOU HAVE GUTS, i == 6.
        CUT.
    THE END.
    TAKE THIS, total, BLOCKBUSTER, total, i.
THE END.

I AM BACK, n, 1.
I AM BACK, pow2, 1.
UNTIL CLIMAX, n < 5.
    TAKE THIS, pow2, DOUBLE MASS, pow2, 2.
    TAKE THIS, n, BLOCKBUSTER, n, 1.
THE END.

ALL IS WELL, "total=", total, "pow2=", pow2.
"""

_CINE_CTRL_4 = """\
DIRECTOR NOTE: Multi-arg function and string concatenation.
ENTRY, GreetSum, [who, a, b].
    I AM BACK, sum, BLOCKBUSTER, a, b.
    COMEBACK, BLOCKBUSTER, BLOCKBUSTER, who, ":", sum.
THE END.

ALL IS WELL, ACTION, GreetSum, ["Cine", 19, 23], false.
"""


SPECS = {
    'cinelang87015': (
        'cinelang',
        'CineLang Tamil-cinema-dialogue prefix-operator compiled language (DIRECTOR NOTE/I AM BACK/SUPERSTAR/TAKE THIS/ALL IS WELL/BLOCKBUSTER..SHARE THE COLLECTION/IF YOU HAVE GUTS/I AM WAITING/UNTIL CLIMAX/ENTRY/ACTION/COMEBACK) / CPython WASI',
        'https://github.com/Avinash-vijay02/cinelang',
        [
            (_CINE_CTRL_1, 'Vanakkam, Superstar !\n5! = 120 calc= 6\n'),
            (_CINE_CTRL_2, 'grade=B inner= 99 elem= 20\nouter= 10\n'),
            (_CINE_CTRL_3, 'total= 12 pow2= 16\n'),
            (_CINE_CTRL_4, 'Cine:42 false\n'),
        ],
        [
            'IF YOU HAVE GUTS, 1 > 2.\n    ALL IS WELL, MissingHero.\nTHE END.\n',
            'SUPERSTAR, Fixed, 10.\nTAKE THIS, Fixed, 20.\nALL IS WELL, Fixed.\n',
            'ENTRY, Add, [a, b].\n    COMEBACK, BLOCKBUSTER, a, b.\nTHE END.\nALL IS WELL, ACTION, Add, [1].\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87015a.py', k], tests, ref)
