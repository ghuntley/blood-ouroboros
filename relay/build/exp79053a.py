D = '__INSERT_TABLE__'


class Source(str):
    pass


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
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def _escape_ll_str(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if right.endswith('\n'):
        fn = 'printfn'
        right_body = right[:-1]
    else:
        fn = 'printf'
        right_body = right
    prog = (
        'module Relay\n\n'
        f'Main = {fn} "{_escape_ll_str(left)}{D}{_escape_ll_str(right_body)}"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'lllang79053': [
        'll-lang',
        'LLM-oriented statically-typed functional language (indentation blocks, ADTs, match, traits, phantom tags) / QuickJS WASI',
    ],
}

wrap = {'lllang79053': emit}

tests = {
    'lllang79053': [
        (
            'module Examples.Basics\n\n'
            'add(a Int)(b Int) Int = a + b\n'
            'double(x Int) = x * 2\n\n'
            'clamp(x Int)(lo Int)(hi Int) Int =\n'
            '  if x < lo\n'
            '    lo\n'
            '  else if x > hi\n'
            '    hi\n'
            '  else x\n\n'
            'example =\n'
            '  y = double 5\n'
            '  add y (clamp 42 0 25)\n\n'
            'Main = printfn (intToStr example)\n',
            '35\n',
        ),
        (
            'module Examples.ADTs\n\n'
            'Shape = Circle Int | Rect Int Int | Empty\n\n'
            'area(s Shape) Int =\n'
            '  match s with\n'
            '  | Circle r -> r * r * 3\n'
            '  | Rect w h -> w * h\n'
            '  | Empty    -> 0\n\n'
            'Main = printfn (intToStr (area (Rect 6 7) + area (Circle 2) + area Empty))\n',
            '54\n',
        ),
        (
            'module Examples.TraitsTags\n\n'
            'tag UserId\n\n'
            'trait Show A =\n'
            '  show(a A) Str\n\n'
            'impl Show Int =\n'
            '  show(n Int) Str = intToStr n\n\n'
            'impl Show Bool =\n'
            '  show(b Bool) Str = if b then "true" else "false"\n\n'
            'triple = \\x. x * 3\n'
            'uid = "u42"[UserId]\n'
            'getUser(id Str[UserId]) = "alice"\n\n'
            'Main = printfn (getUser uid ++ ":" ++ show (triple 7) ++ ":" ++ show true)\n',
            'alice:21:true\n',
        ),
    ],
}

bad = {
    'lllang79053': (
        'module Examples.BadTag\n\n'
        'tag UserId\n'
        'tag Email\n\n'
        'sendEmail(to Str[Email]) = printfn to\n'
        'uid = "user-42"[UserId]\n\n'
        'Main = sendEmail uid\n'
    ),
}


def register(reg):
    reg(
        'lllang79053',
        'qjs',
        ['--std', '--script', '/tools/exp79053a_lllang79053.js'],
        tests['lllang79053'],
        'https://github.com/Neftedollar/ll-lang',
    )
