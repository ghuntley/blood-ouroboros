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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _escape_mamba_dq(s):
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
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    args = []
    if left:
        args.append('"' + _escape_mamba_dq(left) + '"')
    args.append('"' + D + '"')
    if right:
        args.append('"' + _escape_mamba_dq(right) + '"')
    prog = 'say(' + ', '.join(args) + ');\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'mamba77052': [
        'Mamba',
        'Gelbpunkt Mamba dynamic language (function/return, for ->/<-/in, while, exit, arrays, slicing, say, stdlib) / CPython WASI',
    ],
}

wrap = {'mamba77052': emit}

tests = {
    'mamba77052': [
        (
            'say("Hello, World!");\n',
            'Hello, World!',
        ),
        (
            'function fib(n) {\n'
            '    if n <= 1 {\n'
            '        return n;\n'
            '    }\n'
            '    return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'arr = [];\n'
            'for i in 0 -> 5 {\n'
            '    array_push(arr, fib(i));\n'
            '}\n'
            'say(upper("fib:"), arr[1:5], "|", 5 in arr ? "y" : "n");\n',
            'FIB:[1, 1, 2, 3]|y',
        ),
        (
            's = "abcde";\n'
            'out = "";\n'
            'for i in 4 <- 0 {\n'
            '    if i == 1 {\n'
            '        exit;\n'
            '    }\n'
            '    out += s[i];\n'
            '}\n'
            'say(replace(out, "c", "X"), len(out));\n',
            'edX3',
        ),
        (
            'function outer(k) {\n'
            '    function inner(v) {\n'
            '        return v * k;\n'
            '    }\n'
            '    total = 0;\n'
            '    for ch in "AB" {\n'
            '        total += inner(ord(ch));\n'
            '    }\n'
            '    return total;\n'
            '}\n'
            'say(outer(2));\n',
            '262',
        ),
    ],
}

bad = {
    'mamba77052': 'function broken( { say("bad"); }\n',
}


def register(reg):
    reg(
        'mamba77052',
        'python',
        ['-B', '/tools/exp77052a.py', 'mamba77052'],
        tests['mamba77052'],
        'https://github.com/Gelbpunkt/mamba-lang',
    )
