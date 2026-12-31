D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_pythowo_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'pwint("' + _escape_pythowo_str(left) + D + _escape_pythowo_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'pythowo78027': ['PythOwO', 'UwU-themed BASIC/myopl-like esolang (pwease, FWUNCTION, IF/THWEN/EWIF/EWSE/END, WHILE, FOR/TO/STWEP, pwint, lists) / QuickJS WASI'],
}

wrap = {'pythowo78027': emit}

tests = {
    'pythowo78027': [
        (
            'pwint("Hewwo Wowrld!")\n'
            'pwease tehe = 500\n'
            'pwease var = IF tehe == 501 THWEN "tehe is 501" EWIF tehe == 500 THWEN "tehe is 500" EWSE "tehe is not 500 or 501"\n'
            'pwint(var)\n',
            'Hewwo Wowrld!\ntehe is 500\n',
        ),
        (
            'FWUNCTION say(inpuwut)\n'
            '    IF inpuwut == 1 THWEN\n'
            '        pwint("UwU")\n'
            '        WETURN 0\n'
            '    END\n'
            '    IF inpuwut == 2 THWEN\n'
            '        pwint("OwO")\n'
            '        WETURN 1\n'
            '    END\n'
            '    pwint("TwT")\n'
            '    WETURN 2\n'
            'END\n'
            'FWUNCTION fibonacci(n) ->\n'
            '    IF n < 2 THWEN\n'
            '        WETURN 1\n'
            '    EWSE\n'
            '        WETURN fibonacci(n - 1) + fibonacci(n - 2)\n'
            '    END\n'
            'say(1)\n'
            'say(2)\n'
            'say(99)\n'
            'pwint(fibonacci(6))\n',
            'UwU\nOwO\nTwT\n13\n',
        ),
        (
            'pwease i = 0\n'
            'WHILE i < 5 THWEN i = i + 1\n'
            'pwease xs = [10, 20]\n'
            'appwend(xs, 30)\n'
            'extwend(xs, [40, 50])\n'
            'pwease popped = pwp(xs, 1)\n'
            'pwease total = 0\n'
            'FOR j = 0 TO 10 STWEP 2 THWEN\n'
            '    IF j == 2 THWEN CONTINUWU\n'
            '    IF j == 8 THWEN BWEAK\n'
            '    total = total + j\n'
            'END\n'
            'pwint(pwint_ret(i) + ":" + pwint_ret(popped) + ":" + pwint_ret(lwen(xs)) + ":" + pwint_ret(total) + ":" + pwint_ret(is_wist(xs) AND is_nwm(twue)))\n',
            '5:20:4:10:1\n',
        ),
        (
            'pwease add = FWUNCTION(a, b) -> a + b\n'
            'pwint(add(2 ^ 3, 19 % 5))\n',
            '12\n',
        ),
    ],
}

bad = {
    'pythowo78027': 'FWUNCTION broken(x) pwint(x)\n',
}


def register(reg):
    reg(
        'pythowo78027',
        'qjs',
        ['--std', '--script', '/tools/exp78027a_pythowo78027.js'],
        tests['pythowo78027'],
        'esolangs.org/wiki/PythOwO',
    )
