import json

D = '__INSERT_TABLE__'
K = 'sac80023'


class Source(str):
    pass


def _build_lut():
    lut = [None] * 128
    for o in range(128):
        ch = chr(o)
        if ch == '\\':
            lut[o] = '\\\\'
        elif ch == ' ':
            lut[o] = '\\s'
        elif ch == '\n':
            lut[o] = '\\n'
        elif ch == '\r':
            lut[o] = '\\r'
        elif ch == '\t':
            lut[o] = '\\t'
        elif ch == '#':
            lut[o] = '\\#'
        elif ch == ';':
            lut[o] = '\\;'
        elif ch == '$':
            lut[o] = '\\$'
        elif ch == '*':
            lut[o] = '\\*'
        elif o < 32 or o == 127:
            lut[o] = f'\\x{o:02x}'
        else:
            lut[o] = ch
    return lut


_LUT = _build_lut()
_TRANS = {o: _LUT[o] for o in range(128)}


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return d.translate(_TRANS)


def emit_sac(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('. %prt ' + dyn(ch) + '\n')
    parts.append('. %prt ' + D + '\n')
    for ch in _chunk(right):
        parts.append('. %prt ' + dyn(ch) + '\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@SAC_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    before, after = body.split(slot)
    lut_json = json.dumps(_LUT)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const lut = {lut_json};\n'
        f'std.out.puts({json.dumps(before)});\n'
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  parts.push(lut[d.charCodeAt(i)]);\n'
        '  if (parts.length >= 65536) { std.out.puts(parts.join("")); parts.length = 0; }\n'
        '}\n'
        'if (parts.length) std.out.puts(parts.join(""));\n'
        f'std.out.puts({json.dumps(after)});\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    trans_json = json.dumps({str(o): _LUT[o] for o in range(128)})
    return (
        "d = '__INSERT_TABLE__'\n"
        f'_tr = {{int(k): v for k, v in {trans_json}.items()}}\n'
        "enc = d.translate(_tr)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: [
        'Script Assembly Code',
        'Line-addressed assembly esolang (., %prt, %r, %c, %i, %v, %rp, %brk, #import string) / QuickJS',
    ],
}

wrap = {K: emit_sac}

bad = {
    K: [
        '.% prt hi hi hi  abc\n',
        '. %prt \n',
        '. %r %? 1 2\n',
        '. %v %s *undeclared 5\n',
        '. %i %gt 1 2 =missingStack\n',
    ]
}


def register(reg):
    tests = [
        (
            '%r %+ 4 78\n'
            '. %prt $1\n'
            '%r %* 2 $1\n'
            '. %prt \\s$3\\n\n',
            '82 164\n',
        ),
        (
            '. %v %n *i 0\n'
            '%brk 2\n'
            '. %c =one $2\n'
            '%v %c *i 1\n'
            '. %c =two $4\n'
            '%i %ge *i 5 =one =two\n'
            '. %c =ifelse $6\n'
            '. %rp =ifelse 100\n'
            '. %prt *i:done\n',
            '5:done',
        ),
        (
            '. #import string %wit _ ;\n'
            '. %prt _get 0 hihi ;\n'
            '. %prt _cnt abcab ab ;\n',
            'h2',
        ),
        (
            '. %v %n *x 17\n'
            '%r %m *x 5\n'
            '%prt ok:$2\n'
            '. %c =t $3\n'
            '%prt no:$2\n'
            '. %c =f $5\n'
            '. %i %lt *x 10 =t =f\n',
            'no:2',
        ),
    ]
    reg(
        K,
        'qjs',
        ['--std', '--script', '/tools/exp80023a_sac.js'],
        tests,
        'https://esolangs.org/wiki/Script_Assembly_Code',
    )
