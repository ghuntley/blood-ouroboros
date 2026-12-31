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


# 455-byte self-modifying Purple bootstrap header that iterates memory from
# DATA_START (455) until the 0-terminator beyond the end of the source and writes
# every byte verbatim via `oAb`.
_PURPLE_HDR = (
    'iAa'                                                   # 0..2: jump to INIT (108)
    '   '                                                   # 3..5: pad
    '   '                                                   # 6..8: HALT (invalid instr)
    'bbb'                                                   # 9..11: trampoline -> 12
    'bb1' 'a1B' 'bbb' 'oAb' 'bba' 'a1b' 'bbb' 'bb1'         # 12..35: LOOP_BODY part 1
    'B1a' 'bbb' 'bAb' 'aaa' 'aa1' 'aa1' 'aa1' 'iAa'         # 36..59: LOOP_BODY part 2
    + (' ' * 46)                                            # 60..105: pad
    + '"'                                                   # 106: constant 34
    + ']'                                                   # 107: constant 93
    + 'aib' 'aa1' 'bb1' 'bb1' 'BAb'                         # 108..122: c[-2] = 95
    + 'aa1' 'bb1' 'bb1' 'BAb'                               # 123..134: c[-4] = 38
    + ('bbb' * 26)                                          # 135..212: pad to 213
    + 'aib' 'bba' 'aib' 'bbb' 'bb1' 'bb1' 'bb1' 'Ba1'       # 213..236: c[-3] = 431 (P=437)
    + 'bbb' 'bbb' 'aib' 'bba' 'aib' 'bbb' 'bb1' 'bb1'       # 237..260: a=455, c[-1]=-454, b=c[455], jmp 437
    + 'bb1' 'bb1' 'bB1' 'aab' 'bbb' 'bb1' 'B1a' 'bbb'       # 261..284
    + 'bAb' 'aaa' 'aa1' 'aa1' 'aa1' 'iAa'                   # 285..302
    + (' ' * 7)                                             # 303..309: pad
    + ('d' * 127)                                           # 310..436: 127-byte non-zero lookup table
    + 'aib' 'bbb' 'bb1' 'bb1' 'bB1' 'iAb'                   # 437..454: P -> if c[a]==0 jmp 6 else jmp 9
)
assert len(_PURPLE_HDR) == 455


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert '\x00' not in raw
    prog = _PURPLE_HDR + raw
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'purple77021': ['Purple', 'Quintopia self-modifying Aubergine-derived 3-byte-instruction tarpit (a/A/b/B/i/o/1) / QuickJS WASI'],
}

wrap = {'purple77021': emit}

tests = {
    'purple77021': [
        (
            'AA1AA1AA1bA1b1Bo1bb1bbibb1Bi1b     \n ! d l r o W   , o l l e H',
            'Hello, World!\n',
        ),
        (
            'b1bbb1oAbabaa1ab1Ab1Bi1b',
            'b1bbb1oAbabaa1ab1Ab1Bi1b',
        ),
        (
            'bbb' 'aib' 'bba' 'aib' 'bba' 'aib' 'bba' 'bb1'
            'oib' 'oib' 'b1b' 'aaa' 'aaa' 'aaa' 'aaa' 'aaa'
            'aaa' 'aaa' 'aaa' 'oib' '   ',
            'FI\n',
        ),
    ],
}

bad = {
    'purple77021': 'ooo',
}


def register(reg):
    reg(
        'purple77021',
        'qjs',
        ['--std', '--script', '/tools/exp77021a_purple77021.js'],
        tests['purple77021'],
        'https://esolangs.org/wiki/Purple',
    )
