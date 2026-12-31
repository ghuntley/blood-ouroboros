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


def _emit_warp_seg(text):
    out = []
    buf = []
    for c in text:
        o = ord(c)
        if 32 <= o <= 126 and c not in ('"', '\\'):
            buf.append(c)
        else:
            if buf:
                out.append(')"' + ''.join(buf) + '"')
                buf = []
            out.append('(' + str(o))
    if buf:
        out.append(')"' + ''.join(buf) + '"')
    return ''.join(out)


def emit_warp(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '+A' + _emit_warp_seg(left) + ')"' + D + '"' + _emit_warp_seg(right)
    res = Source(prog)
    res.raw = raw
    return res


def _emit_far_seg(text):
    out = []
    buf = []
    for c in text:
        o = ord(c)
        if 32 <= o <= 126 and c not in ('"', '\\'):
            buf.append(c)
        else:
            if buf:
                out.append('$1 "' + ''.join(buf) + '"\n')
                buf = []
            out.append('p X%02X o d\n' % o)
    if buf:
        out.append('$1 "' + ''.join(buf) + '"\n')
    return ''.join(out)


_FAR_PRINT_FN = (
    '@1 1\n'
    '\ts R2 0\n'
    '\tl1\n'
    '\tp :%R2%R1\n'
    '\t?\n'
    '\t\to\n'
    '\t\td\n'
    '\t\tp %R2\n'
    '\t\tp 1\n'
    '\t\ts R2 +\n'
    '\t\td\n'
    '\t\td\n'
    '\t\tj1\n'
    '\tq\n'
    '\td\n'
    'q\n'
)


def emit_far(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = _FAR_PRINT_FN + _emit_far_seg(left) + '$1 "' + D + '"\n' + _emit_far_seg(right)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'warp77017': ['WARP', 'Aldous zodiac WARP object & stack-of-stacks esolang (base-36, +radix, =><$&#:?+%|!*]\\;\'{ }@^(),) / QuickJS WASI'],
    'far77017': ['Far', 'GeorgeGibson Far stack & register language (@fn, $call, ?..q, l/j, :idx, p/g/d/c/e/s/t/r/o/i) / QuickJS WASI'],
}

wrap = {
    'warp77017': emit_warp,
    'far77017': emit_far,
}

tests = {
    'warp77017': [
        (
            ' =aa"Hello World!"%aa@x(!^_x| ',
            'Hello World!',
        ),
        (
            ' *1=na1=liA@z;)!)" ">!na;<!na=na!<li1^liz',
            '1 2 3 5 8 13 21 34 55 89 ',
        ),
        (
            '+A=se6)"Hailstone: ")se@a)" ")se=rese$re2=inre&in2:in:se?-1?^.o=sere^.r@o&se3>se1@r:se:1?1?^.a',
            'Hailstone: 6 6 3 10 5 16 8 4 2',
        ),
        (
            '+A=ix0*65}ix>ix1*66}ix<ix1{ix(!{ix>ix1{ix(!:65:66?-1?)"!"',
            'AB!',
        ),
    ],
    'far77017': [
        (
            "p '!\np 'd\np 'l\np 'r\np 'o\np 'w\np x20\np ',\np 'o\np 'l\np 'l\np 'e\np 'H\nododododododododododododod",
            'Hello, world!',
        ),
        (
            '@1 1\n\ts R2 0\n\tl1\n\tp :%R2%R1\n\to\n\td\n\tp %R2\n\tp 1\n\ts R2 +\n\td\n\td\n\tp X00\n\tp :%R2%R1\n\tp =\n\tp !\n\t?\n\t\td\n\t\td\n\t\td\n\t\td\n\t\tj1\n\tq\n\td\n\td\n\td\n\td\n\tp X0A\n\to\n\td\nq\n$1 "Far OK!"',
            'Far OK!\n',
        ),
        (
            '@2 2\n\tp %R1\n\tp %R2\n\ts R3 +\n\td\n\td\n\tr %R3\nq\ns R1 $2 19 23\nt R1 Number\np %R1\no\nd\np 4\np 10\nc2\np -\no\nd\nd\nd',
            '426',
        ),
        (
            "p 1\np 1\np &\n?\n\tp 'T\n\to\n\td\nq\nd\np ^\n?\n\tp 'X\n\to\n\td\nq\np !\n?\n\tp 'F\n\to\n\td\nq\ne",
            'TF',
        ),
    ],
}

bad = {
    'warp77017': '@a^.missing',
    'far77017': '@1 1\n\ts R1 "unclosed\nq',
}


def register(reg):
    reg(
        'warp77017',
        'qjs',
        ['--std', '--script', '/tools/exp77017a_warp77017.js'],
        tests['warp77017'],
        'https://esolangs.org/wiki/WARP',
    )
    reg(
        'far77017',
        'qjs',
        ['--std', '--script', '/tools/exp77017a_far77017.js'],
        tests['far77017'],
        'https://esolangs.org/wiki/Far',
    )
