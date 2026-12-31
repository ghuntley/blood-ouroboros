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
        elif c == '\a':
            out.append('\\a')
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


def emit_tswizzle(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'AND I\'LL SHOW YOU EVERY VERSION OF "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '" TONIGHT\n'
        'GOODBYE GOODBYE GOODBYE\n'
    )
    return _make_source(raw, prog, 'tswizzle83032')


wrap = {
    'tswizzle83032': emit_tswizzle,
}


# --- Positive controls & negative checks ---

_TSWIZZLE_CTRL_1 = """\
COUNTER ALL YOUR QUICK REMARKS ~> Print, clear screen, and arithmetic output
AND I'LL SHOW YOU EVERY VERSION OF "discarded" TONIGHT
ARE WE IN THE CLEAR YET?
AND I'LL SHOW YOU EVERY VERSION OF "Eras:" + str(1989 - 1900) + "\\n" TONIGHT
GOODBYE GOODBYE GOODBYE
ignored trailing text
"""

_TSWIZZLE_CTRL_2 = """\
COUNTER ALL YOUR QUICK REMARKS ~> Integer input and if/elif/else branching
SPEAK NOW OR FOREVER HOLD YOUR NUMBER ON ME x, y
IF YOU'VE GOT A (x + y > 20) I'M JEALOUS OF AND I'LL SHOW YOU EVERY VERSION OF "high:" + str(x * y) + "\\n" TONIGHT BUT IF YOU'RE (x + y == 20) THAT'S HONESTLY AND I'LL SHOW YOU EVERY VERSION OF "twenty\\n" TONIGHT CAUSE YOU'RE SO GORGEOUS IT ACTUALLY AND I'LL SHOW YOU EVERY VERSION OF "low\\n" TONIGHT
IF YOU'VE GOT A (x - y == 5) I'M JEALOUS OF AND I'LL SHOW YOU EVERY VERSION OF "diff5\\n" TONIGHT CAUSE YOU'RE SO GORGEOUS IT ACTUALLY GOODBYE GOODBYE GOODBYE
GOODBYE GOODBYE GOODBYE
12
8
"""

_TSWIZZLE_CTRL_3 = """\
COUNTER ALL YOUR QUICK REMARKS ~> String input, len(), and nested conditionals with block
SPEAK NOW OR FOREVER HOLD YOUR INVISIBLE STRING TYING ME TO YOU album, tag
IF YOU'VE GOT A (len(album) >= 4 && tag == "gold") I'M JEALOUS OF {
    AND I'LL SHOW YOU EVERY VERSION OF album + ":" + tag + "\\n" TONIGHT
    IF YOU'VE GOT A (not (album == "Red")) I'M JEALOUS OF AND I'LL SHOW YOU EVERY VERSION OF "match\\n" TONIGHT
} CAUSE YOU'RE SO GORGEOUS IT ACTUALLY AND I'LL SHOW YOU EVERY VERSION OF "miss\\n" TONIGHT
GOODBYE GOODBYE GOODBYE
Fearless
gold
"""

_TSWIZZLE_CTRL_4 = """\
COUNTER ALL YOUR QUICK REMARKS ~> Boolean expressions, division/modulo, and EOF pass
SPEAK NOW OR FOREVER HOLD YOUR NUMBER ON ME a, b
IF YOU'VE GOT A ((a % b == 2) || (a // b == 3)) I'M JEALOUS OF AND I'LL SHOW YOU EVERY VERSION OF str(a // b) + "," + str(a % b) + "\\n" TONIGHT
GOODBYE GOODBYE GOODBYE
17
5
"""


SPECS = {
    'tswizzle83032': (
        'TSwizzle',
        'TSwizzle Taylor Swift lyrics esolang (AND I\'LL SHOW YOU EVERY VERSION OF ... TONIGHT, IF YOU\'VE GOT A / BUT IF YOU\'RE / CAUSE YOU\'RE SO GORGEOUS, SPEAK NOW ..., GOODBYE GOODBYE GOODBYE) / CPython WASI',
        'https://github.com/abhilipsasahoo03/TSwizzle',
        [
            (_TSWIZZLE_CTRL_1, 'Eras:89\n'),
            (_TSWIZZLE_CTRL_2, 'twenty\n'),
            (_TSWIZZLE_CTRL_3, 'Fearless:gold\nmatch\n'),
            (_TSWIZZLE_CTRL_4, '3,2\n'),
        ],
        [
            'AND I\'LL SHOW YOU EVERY VERSION OF "missing end"\n',
            'SPEAK NOW OR FOREVER HOLD YOUR NUMBER ON ME n\nAND I\'LL SHOW YOU EVERY VERSION OF str(n) TONIGHT\nGOODBYE GOODBYE GOODBYE\nnot_a_number\n',
            'AND I\'LL SHOW YOU EVERY VERSION OF unknown_var TONIGHT\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83032a.py', k], tests, ref)
