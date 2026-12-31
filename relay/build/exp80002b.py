import json

D = '__INSERT_TABLE__'
K = 'turtlebf80002'


class Source(str):
    pass


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    cells = [0] * 8
    ptr = 0
    out = []
    for c in d:
        b = ord(c)
        j = 0 if b < 32 else min(7, (b - 32) // 12)
        if j > ptr:
            out.append('>' * (j - ptr))
        elif j < ptr:
            out.append('<' * (ptr - j))
        ptr = j
        diff = (b - cells[j]) & 255
        if diff <= 128:
            if diff:
                out.append('+' * diff)
        else:
            out.append('-' * (256 - diff))
        cells[j] = b
        out.append('.')
    out.append('>' * (8 - ptr))
    return ''.join(out)


def emit_turtlebf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@TBF_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'const cells = new Int32Array(8);\n'
        'let ptr = 0;\n'
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  const b = d.charCodeAt(i);\n'
        '  const j = b < 32 ? 0 : Math.min(7, ((b - 32) / 12) | 0);\n'
        '  if (j > ptr) parts.push(">".repeat(j - ptr));\n'
        '  else if (j < ptr) parts.push("<".repeat(ptr - j));\n'
        '  ptr = j;\n'
        '  const diff = (b - cells[j]) & 255;\n'
        '  if (diff <= 128) { if (diff) parts.push("+".repeat(diff)); }\n'
        '  else parts.push("-".repeat(256 - diff));\n'
        '  cells[j] = b;\n'
        '  parts.push(".");\n'
        '}\n'
        'parts.push(">".repeat(8 - ptr));\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        'cells = [0] * 8\n'
        'ptr = 0\n'
        'parts = []\n'
        'for c in d:\n'
        '    b = ord(c)\n'
        '    j = 0 if b < 32 else min(7, (b - 32) // 12)\n'
        '    if j > ptr:\n'
        "        parts.append('>' * (j - ptr))\n"
        '    elif j < ptr:\n'
        "        parts.append('<' * (ptr - j))\n"
        '    ptr = j\n'
        '    diff = (b - cells[j]) & 255\n'
        '    if diff <= 128:\n'
        '        if diff:\n'
        "            parts.append('+' * diff)\n"
        '    else:\n'
        "        parts.append('-' * (256 - diff))\n"
        '    cells[j] = b\n'
        "    parts.append('.')\n"
        "parts.append('>' * (8 - ptr))\n"
        f"print({body!r}.replace({slot!r}, ''.join(parts)), end='')\n"
    )


labels = {
    K: [
        'TurtleBF',
        'Non-renaming Brainfuck derivative adding 2D turtle graphics commands ($ _ ! ?) / QuickJS',
    ],
}

wrap = {K: emit_turtlebf}

bad = {
    K: [
        '+[',
        '+]',
        '<+',
    ]
}


def register(reg):
    tests = [
        (
            '++++>+++++++++[>++++++++++<-]<_[>>!?<<-]_'
            '>++++++++[-<++++++++++>]<-.----.>++++++++++.',
            'OK\n',
        ),
        (
            '+++++>++++++++++[>+++++<-]>+++<<[>>>$<.-<<-]',
            '54321',
        ),
        (
            '_+!?_-'
            '++++++++[>+++++++++<-]>.'
            '>++++++++++[>++++++++++<-]>+++++.'
            '>++++[>++++++++<-]>+.'
            '>++++++++++.',
            'Hi!\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80002b_turtlebf80002.js'], tests, 'https://esolangs.org/wiki/TurtleBF')
