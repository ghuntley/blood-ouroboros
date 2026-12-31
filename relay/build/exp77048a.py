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


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        fn = 'log'
        body = raw[:-1]
    else:
        fn = 'write'
        body = raw
    lines = ['      ' + seg for seg in body.split('\n')]
    prog = (
        'load @fate/base/console\n'
        f'  find {fn}\n\n'
        'task boot\n'
        f'  {fn}\n'
        '    role text\n'
        + '\n'.join(lines)
        + '\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'link77048': [
        'Link',
        'Indentation-tree statically typed language (teamdrumwork/base / Fate: task, form, sift, fork, walk, role, firm/save) / QuickJS WASI',
    ],
}

wrap = {'link77048': emit}

tests = {
    'link77048': [
        (
            'load @fate/base/console\n'
            '  find log\n\n'
            'task greet\n'
            '  take name, like text\n'
            '  like text\n\n'
            "  back 'hello, {name}'\n\n"
            'task boot\n'
            '  mark async\n\n'
            "  log 'hello from fate'\n"
            "  log greet('ada')\n",
            'hello from fate\nhello, ada\n',
        ),
        (
            'load @fate/base/console\n'
            '  find log\n\n'
            'form shape\n'
            '  case square\n'
            '    link side, like number\n'
            '  case rectangle\n'
            '    link width, like number\n'
            '    link height, like number\n\n'
            'task area\n'
            '  take s, like shape\n'
            '  like number\n'
            '  sift s\n'
            '    case square\n'
            '      take side\n'
            '      back multiply(side, side)\n'
            '    case rectangle\n'
            '      take width\n'
            '      take height\n'
            '      back multiply(width, height)\n\n'
            'task boot\n'
            '  firm sq, make square, 5\n'
            '  firm rect, make rectangle, 4, 7\n'
            '  firm total, add(area(sq), area(rect))\n'
            "  log 'total={total}'\n",
            'total=53\n',
        ),
        (
            'load @fate/base/console\n'
            '  find log\n\n'
            'task boot\n'
            '  firm scores, make list, 80, 92, 75\n'
            '  flex sum, 0\n'
            '  walk scores\n'
            '    take x\n'
            '    fork\n'
            '      case is-above(x, 78)\n'
            '        save sum, add(sum, x)\n'
            '      miss\n'
            '        save sum, add(sum, 1)\n'
            "  log 'first={scores.0} sum={sum}'\n",
            'first=80 sum=173\n',
        ),
        (
            'load @fate/base/console\n'
            '  find log\n\n'
            'task boot\n'
            '  save x, text 10\n'
            '  save y, move x\n'
            '  save z, loan y\n'
            '  save w, read z\n'
            '  want is-equal(w, text 10)\n'
            "  log 'val={w}'\n",
            'val=10\n',
        ),
    ],
}

bad = {
    'link77048': (
        'load @fate/base/console\n'
        '  find log\n\n'
        'task greet\n'
        '  take name, like text\n'
        '  like text\n'
        "  back 'hello, {name}'\n\n"
        'task boot\n'
        '  log greet(36)\n'
    ),
}


def register(reg):
    reg(
        'link77048',
        'qjs',
        ['--std', '--script', '/tools/exp77048a_link77048.js'],
        tests['link77048'],
        'github.com/teamdrumwork/base',
    )
