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


def _escape_dog_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c == '\a': out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit_dog(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'bark "' + _escape_dog_dq(left) + D + _escape_dog_dq(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'dog77033': [
        'DOG',
        'Jeremy Ruten DOG esolang (dish/plate/floor cookie piles, plate conditionals, dish repetition, bark/show/give, jump/label) / QuickJS WASI',
    ],
}

wrap = {'dog77033': emit_dog}

tests = {
    'dog77033': [
        (
            '0 Fibonacci numbers from spec (5 terms)\n'
            'fetch 5\n'
            'eat 3\n'
            'drop plate1\n'
            'fetch 1\n'
            'show\n'
            'bark ", "\n'
            'drop dish1\n'
            'fetch 1\n'
            'show\n'
            'bark ", "\n'
            'drop dish2\n'
            'label loop\n'
            '  fetch dish1\n'
            '  fetch dish2\n'
            '  show\n'
            '  bark ", "\n'
            '  clear dish3\n'
            '  drop dish3\n'
            '  clear dish1\n'
            '  pickup dish2\n'
            '  drop dish1\n'
            '  pickup dish3\n'
            '  drop dish2\n'
            '  pickup plate1\n'
            '  eat 1\n'
            '  drop plate1\n'
            'plate1 jump loop\n'
            'fetch dish1\n'
            'fetch dish2\n'
            'show\n',
            '1, 1, 2, 3, 5',
        ),
        (
            '0 Multiplication via dish repetition and early die\n'
            'fetch 6\n'
            'drop dish1\n'
            'fetch 7\n'
            'drop dish2\n'
            'dish1 fetch dish2\n'
            'give\n'
            'die\n'
            'bark "UNREACHABLE"\n',
            '42',
        ),
        (
            '0 Hello world and plate conditional skip\n'
            'clear plate0\n'
            'plate0 bark "SKIP"\n'
            'bark "Hello world!\\n"\n',
            'Hello world!\n',
        ),
    ],
}

bad = {
    'dog77033': 'drop 5\n',
}


def register(reg):
    reg(
        'dog77033',
        'qjs',
        ['--std', '--script', '/tools/exp77033c_dog77033.js'],
        tests['dog77033'],
        'https://esolangs.org/wiki/DOG',
    )
