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


def _escape_vetri_str(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('"' + _escape_vetri_str(left) + '" prints\n')
    parts.append('"' + D + '" prints\n')
    if right:
        parts.append('"' + _escape_vetri_str(right) + '" prints\n')
    prog = ''.join(parts)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'vetri79022': [
        'Vetri',
        'Stack-based language with structs, functions, locals/globals, memory cells, and C-escaped strings / QuickJS WASI',
    ],
}

wrap = {'vetri79022': emit}

tests = {
    'vetri79022': [
        (
            'fn fib ( n -- r )\n'
            '  if n 2 < then\n'
            '    n return\n'
            '  else\n'
            '    n 1 - fib n 2 - fib +\n'
            '  endif\n'
            'endfn\n'
            '\n'
            '7 fib printi " " prints\n'
            '29 5 /% swap printi ":" prints printi nl\n',
            '13 5:4\n',
        ),
        (
            'struct Point x y endstruct\n'
            'struct Line p1 p2 endstruct\n'
            'new @Point -> p\n'
            '10 p .= @Point x\n'
            '20 p .= @Point y\n'
            'new @Line -> l\n'
            'p l .= @Line p1\n'
            'new @Point l .= @Line p2\n'
            'l . @Line p1 . @Point x printi nl\n'
            '"Hello!" -> s\n'
            '1 s b[] printc nl\n'
            'alloc 4 -> arr\n'
            '99 2 arr []=\n'
            '2 arr [] printi nl\n',
            '10\ne\n99\n',
        ),
        (
            'fn sum_range ( n -- acc )\n'
            '  local i\n'
            '  1 -> i\n'
            '  0 -> acc\n'
            '  while i n <= do\n'
            '    i +=> acc\n'
            '    1 +=> i\n'
            '  endwhile\n'
            '  acc return\n'
            'endfn\n'
            '\n'
            '5 sum_range -> total\n'
            'total printi "," prints\n'
            '1 2 3 rot printi printi printi "," prints\n'
            '"abc" "abc" streq printi "," prints\n'
            '"vetri" strlen printi nl\n',
            '15,132,1,5\n',
        ),
        (
            '# Escapes and elif branch\n'
            '12 -> v\n'
            'if v 10 < then\n'
            '  "lt10" prints\n'
            'elif v 20 < then\n'
            '  "mid\\t\\"ok\\"\\\\" prints\n'
            'else\n'
            '  "ge20" prints\n'
            'endif\n'
            'nl\n'
            '0 exit\n',
            'mid\t"ok"\\\n',
        ),
    ],
}

bad = {
    'vetri79022': 'if 1 then\n  "unclosed" prints\n',
}


def register(reg):
    reg(
        'vetri79022',
        'qjs',
        ['--std', '--script', '/tools/exp79022a_vetri79022.js'],
        tests['vetri79022'],
        'github.com/vetri-lang/Vetri',
    )
