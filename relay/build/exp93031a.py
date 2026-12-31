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


def _emit_punkt_segment(s, stmts):
    if not s:
        return
    lines = s.split('\n')
    for idx, line in enumerate(lines):
        line_nl = idx < len(lines) - 1
        if '"' not in line:
            if line_nl:
                stmts.append(f'println "{line}" .')
            elif line:
                stmts.append(f'print "{line}" .')
        else:
            parts = line.split('"')
            for pidx, part in enumerate(parts):
                if part:
                    stmts.append(f'print "{part}" .')
                if pidx < len(parts) - 1:
                    stmts.append('print \'"\' .')
            if line_nl:
                stmts.append('println "" .')


def emit_punkt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = []
    _emit_punkt_segment(left, stmts)
    if right.startswith('\n'):
        stmts.append(f'println "{D}" .')
        _emit_punkt_segment(right[1:], stmts)
    else:
        stmts.append(f'print "{D}" .')
        _emit_punkt_segment(right, stmts)
    prog = 'main {\n  ' + '\n  '.join(stmts) + '\n}\n'
    return _make_source(raw, prog, 'punkt93031')


wrap = {
    'punkt93031': emit_punkt,
}


_PUNKT_CTRL_1 = """\
# Recursive function, if/else, and dot-terminated statements #
function fib <int n> -> int {
    if n <= 1 {
        return n .
    } else {
        return fib(n - 1) + fib(n - 2) .
    }
}

main {
    # Line comment: compute Fibonacci numbers
    const limit = 7 .
    var k = 0 .
    while k < limit {
        print fib(k) .
        if k + 1 < limit {
            print ',' .
        }
        k = k + 1 .
    }
    println "" .
}
"""

_PUNKT_CTRL_2 = """\
# First-class lambdas, higher-order functions, and for-loop (init omits '.')
function apply_twice <<int> -> int f, int x> -> int {
    return f(f(x)) .
}

main {
    const add3 = <int v> -> int { return v + 3 . } .
    var sum = 0 .
    for var i = 1, i <= 4, i = i + 1 {
        sum = sum + apply_twice(add3, i) .
    }
    print "sum=" .
    println sum .
}
"""

_PUNKT_CTRL_3 = """\
# Booleans, characters, floats, arrays, sizeof, and short-circuit logic
function check_char <char c> -> bool {
    return c >= 'A' && c <= 'Z' .
}

main {
    const arr = alloc [int](4) .
    arr[0] = 10 .
    arr[1] = 20 .
    arr[2] = arr[0] + arr[1] .
    arr[3] = sizeof arr .
    const half = .5e1 .
    print check_char('K') .
    print ':' .
    print arr[2] .
    print ':' .
    print arr[3] .
    print ':' .
    println half .
    dealloc arr .
}
"""

_PUNKT_CTRL_4 = """\
# Nested lexical scopes, char literals including '"', and void helper
function banner <string tag, int count> -> void {
    print '[' .
    print tag .
    print ']' .
    if count > 0 {
        print '"' .
    }
    return .
}

main {
    var x = 100 .
    {
        var x = 42 .
        banner("ok", x % 5) .
        print x .
    }
    print '/' .
    println x .
}
"""


SPECS = {
    'punkt93031': (
        'Punkt',
        'Punkt procedural/functional language (. terminators, # comments, function/main, <Params> -> Type lambdas, const/var, if/else, while, for, raw strings, char literals, print/println) / CPython WASI',
        'https://github.com/vmishelcs/Punkt',
        [
            (_PUNKT_CTRL_1, '0,1,1,2,3,5,8\n'),
            (_PUNKT_CTRL_2, 'sum=34\n'),
            (_PUNKT_CTRL_3, 'true:30:4:5.0\n'),
            (_PUNKT_CTRL_4, '[ok]"42/100\n'),
        ],
        [
            # Reassigning const variable
            'main { const x = 1 . x = 2 . }\n',
            # Non-void function finishing without return statement
            'function bad <int a> -> int { var y = a + 1 . } main { println bad(3) . }\n',
            # For-loop declaration erroneously ending with '.'
            'main { for var i = 0., i < 3, i = i + 1 { println i . } }\n',
            # Identifier exceeding 32-character maximum length
            'main { var a_very_long_identifier_exceeding_32_chars = 1 . }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93031a.py', k], tests, ref)
