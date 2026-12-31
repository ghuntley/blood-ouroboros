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


def _escape_cstr(s):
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


def emit_cassette(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'import IO;\nIO.print("' + _escape_cstr(left) + D + _escape_cstr(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_jai(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        '#import "Basic";\n'
        'main :: () {\n'
        '    print("' + _escape_cstr(left) + D + _escape_cstr(right) + '");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'cassette77046': [
        'Cassette',
        'Cassette functional language (import, def/do/end, let, if/else, tail recursion, <>, #, String.join, IO.print) / QuickJS WASI',
    ],
    'jai77046': [
        'JAI',
        'JAI procedural language (#import Basic/Print, :: procedures/constants, := vars, for/while/if, formatted print) / QuickJS WASI',
    ],
}

wrap = {
    'cassette77046': emit_cassette,
    'jai77046': emit_jai,
}

tests = {
    'cassette77046': [
        (
            'import IO;\n'
            'def repeat(s, n) do\n'
            '  def loop(acc, k) do\n'
            '    if k == 0, acc\n'
            '    else loop(acc <> s, k - 1)\n'
            '    end\n'
            '  end;\n'
            '  loop("", n)\n'
            'end;\n'
            'IO.print(repeat("ab", 3));\n',
            'ababab',
        ),
        (
            'import IO, String;\n'
            'let parts = ["GET", "/index", "1.0"];\n'
            'let msg = String.join(parts, " ");\n'
            'IO.print(msg);\n',
            'GET /index 1.0',
        ),
        (
            'import IO;\n'
            'let word = "cassette";\n'
            'let n = # word;\n'
            'let res = if n == 8, (n * 5) + 2 else 0 end;\n'
            'IO.print(res);\n',
            '42',
        ),
    ],
    'jai77046': [
        (
            '#import "Basic";\n'
            '// entry point\n'
            'main :: () {\n'
            '    /* block comment */\n'
            '    print("Hello, World!\\n");\n'
            '}\n',
            'Hello, World!\n',
        ),
        (
            '#import "Basic";\n'
            'fact :: (n: int) -> int {\n'
            '    if n <= 1 return 1;\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'main :: () {\n'
            '    sum := 0;\n'
            '    for i: 1..4 {\n'
            '        sum += i;\n'
            '    }\n'
            '    print("fact=%, sum=%", fact(5), sum);\n'
            '}\n',
            'fact=120, sum=10',
        ),
        (
            '#import "Print";\n'
            'LIMIT :: 5;\n'
            'main :: () {\n'
            '    x := 1;\n'
            '    while x < LIMIT {\n'
            '        x *= 2;\n'
            '    }\n'
            '    if x == 8 print("ok:%", x); else print("no");\n'
            '}\n',
            'ok:8',
        ),
    ],
}

bad = {
    'cassette77046': 'import IO;\nIO.print(undefined_ident);\n',
    'jai77046': '#import "Basic";\nbroken :: () {\n    print("missing main");\n}\n',
}


def register(reg):
    reg(
        'cassette77046',
        'qjs',
        ['--std', '--script', '/tools/exp77046a_cassette77046.js'],
        tests['cassette77046'],
        'https://github.com/protestContest/Cassette',
    )
    reg(
        'jai77046',
        'qjs',
        ['--std', '--script', '/tools/exp77046a_jai77046.js'],
        tests['jai77046'],
        'https://pldb.io/concepts/jai.html',
    )
