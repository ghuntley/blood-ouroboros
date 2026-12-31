D = '__INSERT_TABLE__'
K = 'tsb80052'


class Source(str):
    pass


def _escape_tsb_str(s):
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
        else:
            assert 32 <= o < 127, f'unsupported char {o}'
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
    tag = '~TSB0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~TSB%d~' % i
    return tag


def emit_tsb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = '#0 = "' + _escape_tsb_str(left) + D + _escape_tsb_str(right) + '"\nout #0\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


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
        + "'));\n"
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


labels = {
    K: ['Tsb', 'Extended-Stack (#N, ##N) high-level Seabass target with math, labels, functions, and conditionals / QuickJS'],
}

wrap = {K: emit_tsb}

bad = {
    K: [
        '#0 = "unterminated\n',
        'jump :missing_label\n',
        '#0 = 10\\0\n',
    ]
}


def register(reg):
    tests = [
        (
            '#0 = "Hello, World!";out #0\n',
            'Hello, World!',
        ),
        (
            '#3 = 3\n'
            '#5 = 5\n'
            '#15 = 15\n'
            '#8 = 0\n'
            '#0 = "Fizz"\n'
            '#1 = "Buzz"\n'
            '#2 = "FizzBuzz"\n'
            '#14 = "\\n"\n'
            '#4 = 15/max\n'
            '#6 = 1/counter\n'
            ':7\n'
            'if #6<=#4:\n'
            '    #7 = #6%#15\n'
            '    if #7=#8:\n'
            '        outn #2\n'
            '    else:\n'
            '        #7 = #6%#5\n'
            '        if #7=#8:\n'
            '            outn #1\n'
            '        else:\n'
            '            #7 = #6%#3\n'
            '            if #7=#8:\n'
            '                outn #0\n'
            '            else:\n'
            '                out #6\n'
            '                out #14\n'
            '    #6++\n'
            '    jump :7\n',
            '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
        ),
        (
            'fun 3:\n'
            '    square #0\n'
            '#1 = 5\n'
            '##1 = 7\n'
            '#2 = 5\n'
            'run fun3 #2 #3\n'
            '#4 = "sq="\n'
            'out #4\n'
            'outn #3\n'
            'out #5\n',
            'sq=25\n7',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80052a_tsb.js'], tests, 'https://esolangs.org/wiki/Tsb')
