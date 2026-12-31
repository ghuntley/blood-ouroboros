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


def emit_medley(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Medley wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'juice "' + _escape_c_double(left) + D + _escape_c_double(right) + '" |\n'
    return _make_source(raw, prog, 'medley88053')


wrap = {
    'medley88053': emit_medley,
}


# --- Positive controls & negative checks ---

_MEDLEY_CTRL_1 = """\
:: Types, booleans, conditionals, and logical operators
stringberry title is "medley" |
boolberry best is organic |
boolberry fake is gmo |
intberry teamSize is 6 |
floatberry ourIQ is 156.7 |

ifmelon 1 plus 1 equals 2 apple nut fake ->
    juice title plus ":" plus teamSize plus ":" plus ourIQ |
<- elifmelon best orange fake ->
    juice "unreachable" |
<- elsemelon ->
    juice "else" |
<-

ifmelon teamSize more 10 ->
    juice "big" |
<- elifmelon teamSize more equals 6 ->
    juice "ok" |
<- elsemelon ->
    juice "small" |
<-
"""

_MEDLEY_CTRL_2 = """\
:: Iterative Fibonacci, formelon, whilemelon, and ++/--
intberry blend fibonacci(intberry num) ->
    intberry num1 is 0 |
    intberry num2 is 1 |
    intberry sum |
    intberry i is 0 |
    formelon i is 0 | i less num | i++ ->
        sum is num1 plus num2 |
        num1 is num2 |
        num2 is sum |
    <-
    squeeze num2 |
<-

juice "fib5=" plus fibonacci(5) |

intberry k is 3 |
whilemelon k more 0 ->
    juice "k=" plus k |
    k-- |
<-
"""

_MEDLEY_CTRL_3 = """\
:: Recursive factorial, toCelsius, oddOrEven, and baskets
stringberry blend oddOrEven(intberry num) ->
    ifmelon num mod 2 equals 0 ->
        squeeze "The number is even." |
    <- elsemelon ->
        squeeze "The number is odd." |
    <-
<-

floatberry blend toCelsius(floatberry fahrenheit) ->
    squeeze (5 divby 9) times (fahrenheit minus 32) |
<-

intberry blend firstFactorial(intberry num) ->
    ifmelon num equals 0 orange num equals 1 ->
        squeeze 1 |
    <-
    squeeze num times firstFactorial(num minus 1) |
<-

berrybasket~stringberry~ toppings is ~"strawberry" ; "blueberry"~ |
fruitbasket~stringberry, stringberry~ flavors is ~~"lemon","tart" ; "starfruit","sweet"~~ |
toppings[1] is "raspberry" |

juice oddOrEven(7) |
juice "C=" plus toCelsius(212.0) |
juice "5!=" plus firstFactorial(5) |
juice toppings[0] plus "+" plus toppings[1] plus ":" plus flavors["starfruit"] |
"""

_MEDLEY_CTRL_4 = """\
:: Escapes, negative numbers, divby/mod, and short-circuit logic
intberry neg is -7 |
intberry pos is 10 |
juice "Tab\\t\\"Q\\"\\\\" plus (pos plus neg) |
juice "mod=" plus (17 mod 5) |
boolberry zeroCheck is (pos equals 0) apple (1 divby 0 equals 1) |
boolberry orCheck is (pos equals 10) orange (1 divby 0 equals 1) |
juice zeroCheck |
juice orCheck |
"""


SPECS = {
    'medley88053': (
        'Medley',
        'Medley statically-typed fruit-themed language (:: comments, | terminator, ->/<- blocks, stringberry/boolberry/intberry/floatberry/berrybasket/fruitbasket, is, blend/squeeze, ifmelon/elifmelon/elsemelon, formelon/whilemelon, word ops, juice stdout) / CPython WASI',
        'https://github.com/meganmrichardson/Medley',
        [
            (_MEDLEY_CTRL_1, 'medley:6:156.7\nok\n'),
            (_MEDLEY_CTRL_2, 'fib5=8\nk=3\nk=2\nk=1\n'),
            (_MEDLEY_CTRL_3, 'The number is odd.\nC=100.0\n5!=120\nstrawberry+raspberry:sweet\n'),
            (_MEDLEY_CTRL_4, 'Tab\t"Q"\\3\nmod=2\ngmo\norganic\n'),
        ],
        [
            '',
            'juice "unterminated |\n',
            'intberry x is 5\njuice x |\n',
            'intberry x is "wrong_type" |\n',
            'intberry uninit |\njuice uninit |\n',
            'ifmelon organic ->\njuice "missing close" |\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88053a.py', k], tests, ref)
