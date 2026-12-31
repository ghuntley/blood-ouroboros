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


def emit_minim(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MINIM wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'WHERE Main\n'
        '    | StartFrom "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        '    | WriteToConsoleAs [AddLeft ""]\n'
    )
    return _make_source(raw, prog, 'tmin83016')


def emit_crispy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Crispy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'crispy83016')


wrap = {
    'tmin83016': emit_minim,
    'crispy83016': emit_crispy,
}


# --- Positive controls & negative checks ---

_MINIM_CTRL_1 = """\
WHERE Main
    | StartFrom "Amanda, 40000, 0; John, 20000, 1000; Pauline, 10000, 8000; Rico, 40000, 2000"
    + #Text_raw
    | Split "; "
    | Map [| Split ", " | Person_Finances [At 0] [| At 1 | ToInt] [| At 2 | ToInt]]
    | WriteToConsoleAs [MessageAverage Savings "Average savings: $"]
    | WriteToConsoleAs [MessageAverage Debt "Average debt: $"]

    WHERE PERSON_FINANCES
        - TEXT #Name
        - INT #Savings
        - INT #Debt

    WHERE MessageAverage
        - FUNCTION #Fn
        - TEXT #Text_prefix
        | Map #Fn
        | Sum
        | DivideDecimal [#Input_MessageAverage | Length]
        | ToText
        | AddLeft #Text_prefix
"""

_MINIM_CTRL_2 = """\
WHERE Main
    | StartFrom "3,12,7,15,2"
    | Split ","
    | Map ToInt
    | Filter [GreaterThan 5]
    | Map Square
    | OverwriteAt 0 99
    | DeleteAt 2
    | Slice 0 2
    | WriteToConsoleAs [ToText]
"""

_MINIM_CTRL_3 = """\
WHERE Main
    | StartFrom 5
    | ToTuple2 [If [GreaterThan 3] [Add 10] [Add 1]] [| GreaterThan 10 | Not]
    | WriteToConsoleAs [ToText]
    | StartFrom 10
    | DivideDecimal 4
    | WriteToConsoleAs [ToText]
"""

_MINIM_CTRL_4 = """\
WHERE Main
    | StartFrom 7
    + #Orig
    | ScaleAdd 3
    | Add #Orig
    | WriteToConsoleAs [ToText]

WHERE ScaleAdd
    - INT #Factor
    | Square
    | Add #Factor
"""

_CRISPY_CTRL_1 = """\
val fib = fun n -> if n < 2 {
    n
} else {
    fib(n - 2) + fib(n - 1)
}
println(fib(20))
"""

_CRISPY_CTRL_2 = """\
val result = if true {
    1 + 1
    "Hello"
}
val nothing = if false {
    42
}
val branch = if 5 < 2 {
    "a"
} else if 3 == 3 {
    "b"
} else {
    "c"
}
println(result, nothing, branch, 1 == 1)
"""

_CRISPY_CTRL_3 = """\
var i = 0
var sum = 0
while i < 5 {
    sum = sum + i++
}
val list = [10, 20, 30]
for var j = 0; j < len(list); j++ {
    sum = sum + list[j]
}
val add_3 = fun a, b, c -> {
    val temp = a + b
    val result = temp + c
    return result
}
println(add_3(sum, 1, 2))
"""

_CRISPY_CTRL_4 = """\
val make_acc = fun start -> {
    var total = start
    fun delta -> {
        total = total + delta
        total
    }
}
val acc = make_acc(100)
val ping = fun -> "ok"
println(ping() + ":" + acc(15) + ":" + acc(27))
"""


SPECS = {
    'tmin83016': (
        'translator_minim',
        'MINIM functional statically-typed pipeline language (WHERE/- TYPE #param/+ #var/| pipelines/Map/Filter/If/WriteToConsoleAs) / CPython WASI',
        'https://github.com/jTafelmaier/translator_minim',
        [
            (_MINIM_CTRL_1, 'Average savings: $27500\nAverage debt: $2750\n'),
            (_MINIM_CTRL_2, '[99, 49]\n'),
            (_MINIM_CTRL_3, '(15, True)\n2.5\n'),
            (_MINIM_CTRL_4, '59\n'),
        ],
        [
            'WHERE Helper\n    | StartFrom 1\n',
            'WHERE Main\n    | StartFrom 1\n    | Add #Missing\n',
            'WHERE Main\n    | StartFrom 1\n    | Scale "bad"\nWHERE Scale\n    - INT #Factor\n    | Add #Factor\n',
        ],
    ),
    'crispy83016': (
        'crispy',
        'Crispy dynamically-typed scripting language (var/val/nil/if-else exprs/while/for/lists/len/fun closures/return/println) / CPython WASI',
        'https://github.com/Funkschy/crispy',
        [
            (_CRISPY_CTRL_1, '6765\n'),
            (_CRISPY_CTRL_2, 'Hello nil b true\n'),
            (_CRISPY_CTRL_3, '73\n'),
            (_CRISPY_CTRL_4, 'ok:115:142\n'),
        ],
        [
            'val greeting = "Hello World"\ngreeting = "How are you?"\n',
            'println(undeclared_var)\n',
            'val add = fun a, b -> a + b\nprintln(add(1))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83016a.py', k], tests, ref)
