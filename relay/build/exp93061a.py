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


def _escape_ardent_dq(s):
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


def emit_ardent(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ardent wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Let it be proclaimed: "' + _escape_ardent_dq(left) + D + _escape_ardent_dq(right) + '"\n'
    return _make_source(raw, prog, 'ardent93061')


wrap = {
    'ardent93061': emit_ardent,
}


_ARDENT_CTRL_1 = """\
Note: Spells, Try/Catch/Finally, Spirits, and Phrase concatenation
Let it be known throughout the land, a phrase named hero is of "Aragorn".
By decree of the elders, a spell named bless is cast upon a warrior known as name:
    Let it be proclaimed: "Hail, " + name + "!"
    And let it return "Blessed " + name

Let it be known throughout the land, a phrase named res is of Invoke the spell bless upon hero.
Let it be proclaimed: res

Try:
    Invoke the spirit of math.divide upon 10, 0
Catch the curse as omen:
    Let it be proclaimed: "Caught: " + omen
Finally:
    Let it be proclaimed: "len=" + Invoke the spirit of system.len upon hero
"""

_ARDENT_CTRL_2 = """\
Note: Orders, Tomes, For each, where, transformed as, abideth in, and cast
Let it be known, an order named nums is of [1, 4, 7, 2, 9] scrolls.
Let it be known, an order named big is of nums where it > 3.
Let it be known, an order named doubled is of big transformed as it * 2.
Let it be proclaimed: doubled

Let it be known, a tome named stats is of {"str": 18, "dex": 14}.
For each k, v in stats:
    Let it be proclaimed: k + "=" + cast v as phrase
Done

Let it be proclaimed: "has7=" + cast (7 abideth in big) as phrase
"""

_ARDENT_CTRL_3 = """\
Aside:
    Bubble sort using Whilst, Should the fates decree, Cease, Continue, and index assignment
End Aside
Let it be known throughout the land, an order named arr is of [64, 34, 25, 12, 22, 11, 90] scrolls
Let it be known throughout the land, a number named n is of 7 winters
Let it be known throughout the land, a number named i is of 0 winters
Let it be known throughout the land, a number named j is of 0 winters
Let it be known throughout the land, a number named temp is of 0 winters

Whilst i < n - 1:
    Let j become 0
    Whilst j < n - i - 1:
        Should the fates decree arr[j] > arr[j + 1]:
            Let temp become arr[j]
            arr[j] be arr[j + 1]
            arr[j + 1] be temp
        Done
        Let j become j + 1
    Done
    Let i become i + 1
Done

Let it be proclaimed arr

let sum:whole be 0
let k be 0
Whilst k < 10:
    Let k become k + 1
    Should the fates decree k is equal to 3 then Continue
    Should the fates decree k surpasseth 6 then Cease
    Let sum become sum + k
Done
Let it be proclaimed: "sum=" + cast sum as phrase
"""

_ARDENT_CTRL_4 = """\
Proclaim:
    Recursive factorial spell with typed parameter and poetic comparisons
By decree of the elders, a spell named fact is cast upon a warrior known as n:whole:
    Should the fates decree n remaineth below 2 then And let it return 1
    And let it return n * Invoke the spell fact upon n - 1

let f6:whole be Invoke the spell fact upon 6
let flag:truth be True
Should the fates decree f6 is greater than 700 and flag and not False:
    Let it be proclaimed: "fact(6)=" + cast f6 as phrase
Done
"""


SPECS = {
    'ardent93061': (
        'Ardent',
        'Ardent poetic literature-style programming language (Let it be known/is of & let..be, number/whole/phrase/truth/order/tome, Should the fates decree, Whilst/For each/Cease/Continue, where/transformed as/abideth in, By decree of the elders spells, Try/Catch/Finally, spirits, Let it be proclaimed stdout) / CPython WASI',
        'https://github.com/Emir2099/Ardent',
        [
            (
                _ARDENT_CTRL_1,
                'Hail, Aragorn!\n'
                'Blessed Aragorn\n'
                "Caught: A curse was cast: Division by zero in spirit 'math.divide'.\n"
                'len=7\n',
            ),
            (
                _ARDENT_CTRL_2,
                '[ 8, 14, 18 ]\n'
                'str=18\n'
                'dex=14\n'
                'has7=True\n',
            ),
            (
                _ARDENT_CTRL_3,
                '[ 11, 12, 22, 25, 34, 64, 90 ]\n'
                'sum=18\n',
            ),
            (
                _ARDENT_CTRL_4,
                'fact(6)=720\n',
            ),
        ],
        [
            'Invoke the spirit of math.divide upon 10, 0\n',
            'Let it be proclaimed: missing_hero\n',
            'Let it be proclaimed: "unterminated\n',
            'let x:whole be "not_a_number"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = labels
tools = {
    'ardent93061': ['/tools/exp93061a.py', '/tools/lang_ardent.py'],
}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93061a.py', k], tests, ref)
