import json

D = '__INSERT_TABLE__'
K = 'bfjumpfirst80046'
REF = 'https://esolangs.org/wiki/Brainfuck_but_you_get_to_jump_back_to_first'


class Source(str):
    pass


# Initialize 4 anchor cells [38, 53, 96, 124] at ptr=0, leaving tape[4]=0
_INIT = '>>>>++++++[<<<<++++++>+++++++++>++++++++++++++++>+++++++++++++++++++++>-]<<<<++>->>--<<<'
_RESET = '[-]>[-]>[-]>[-]<<<'
_PLUS = ['+' * i for i in range(128)]
_MINUS = ['-' * i for i in range(128)]
_MOVE = [['<' * (p - b) if p > b else '>' * (b - p) for b in range(4)] for p in range(4)]


def _encode_bf(s):
    if not s:
        return ''
    v0, v1, v2, v3 = 38, 53, 96, 124
    ptr = 0
    out = [_INIT]
    ap = out.append
    plus = _PLUS
    minus = _MINUS
    move = _MOVE
    for b in s.encode('ascii'):
        c0 = (ptr if ptr > 0 else 0) + (b - v0 if b >= v0 else v0 - b)
        c1 = (ptr - 1 if ptr >= 1 else 1 - ptr) + (b - v1 if b >= v1 else v1 - b)
        c2 = (ptr - 2 if ptr >= 2 else 2 - ptr) + (b - v2 if b >= v2 else v2 - b)
        c3 = (3 - ptr) + (b - v3 if b >= v3 else v3 - b)
        best = 0
        bc = c0
        bv = v0
        if c1 < bc:
            best = 1
            bc = c1
            bv = v1
        if c2 < bc:
            best = 2
            bc = c2
            bv = v2
        if c3 < bc:
            best = 3
            bv = v3
        if best != ptr:
            ap(move[ptr][best])
        if b > bv:
            ap(plus[b - bv])
        elif b < bv:
            ap(minus[bv - b])
        ap('.')
        ptr = best
        if best == 0:
            v0 = b
        elif best == 1:
            v1 = b
        elif best == 2:
            v2 = b
        else:
            v3 = b
    if ptr > 0:
        ap(move[ptr][0])
    ap(_RESET)
    return ''.join(out)


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return _encode_bf(d)


def emit_bfjf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _encode_bf(left) + D + _encode_bf(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@BFJF_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'const plus = new Array(128);\n'
        'const minus = new Array(128);\n'
        'plus[0] = ""; minus[0] = "";\n'
        'for (let i = 1; i < 128; i++) { plus[i] = plus[i - 1] + "+"; minus[i] = minus[i - 1] + "-"; }\n'
        'const move = [["", ">", ">>", ">>>"], ["<", "", ">", ">>"], ["<<", "<", "", ">"], ["<<<", "<<", "<", ""]];\n'
        'let enc = "";\n'
        'if (d.length > 0) {\n'
        f'  const parts = [{json.dumps(_INIT)}];\n'
        '  let v0 = 38, v1 = 53, v2 = 96, v3 = 124, ptr = 0;\n'
        '  for (let i = 0; i < d.length; i++) {\n'
        '    const b = d.charCodeAt(i);\n'
        '    const c0 = ptr + (b >= v0 ? b - v0 : v0 - b);\n'
        '    const c1 = (ptr >= 1 ? ptr - 1 : 1 - ptr) + (b >= v1 ? b - v1 : v1 - b);\n'
        '    const c2 = (ptr >= 2 ? ptr - 2 : 2 - ptr) + (b >= v2 ? b - v2 : v2 - b);\n'
        '    const c3 = (3 - ptr) + (b >= v3 ? b - v3 : v3 - b);\n'
        '    let best = 0, bc = c0, bv = v0;\n'
        '    if (c1 < bc) { best = 1; bc = c1; bv = v1; }\n'
        '    if (c2 < bc) { best = 2; bc = c2; bv = v2; }\n'
        '    if (c3 < bc) { best = 3; bv = v3; }\n'
        '    if (best !== ptr) parts.push(move[ptr][best]);\n'
        '    if (b > bv) parts.push(plus[b - bv]);\n'
        '    else if (b < bv) parts.push(minus[bv - b]);\n'
        '    parts.push(".");\n'
        '    ptr = best;\n'
        '    if (best === 0) v0 = b; else if (best === 1) v1 = b; else if (best === 2) v2 = b; else v3 = b;\n'
        '  }\n'
        '  if (ptr > 0) parts.push(move[ptr][0]);\n'
        f'  parts.push({json.dumps(_RESET)});\n'
        '  enc = parts.join("");\n'
        '}\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "plus = ['+' * i for i in range(128)]\n"
        "minus = ['-' * i for i in range(128)]\n"
        "move = [['<' * (p - b) if p > b else '>' * (b - p) for b in range(4)] for p in range(4)]\n"
        "if not d:\n"
        "    enc = ''\n"
        "else:\n"
        "    v0, v1, v2, v3, ptr = 38, 53, 96, 124, 0\n"
        f"    out = [{_INIT!r}]\n"
        "    ap = out.append\n"
        "    for b in d.encode('ascii'):\n"
        "        c0 = ptr + (b - v0 if b >= v0 else v0 - b)\n"
        "        c1 = (ptr - 1 if ptr >= 1 else 1 - ptr) + (b - v1 if b >= v1 else v1 - b)\n"
        "        c2 = (ptr - 2 if ptr >= 2 else 2 - ptr) + (b - v2 if b >= v2 else v2 - b)\n"
        "        c3 = (3 - ptr) + (b - v3 if b >= v3 else v3 - b)\n"
        "        best, bc, bv = 0, c0, v0\n"
        "        if c1 < bc:\n"
        "            best, bc, bv = 1, c1, v1\n"
        "        if c2 < bc:\n"
        "            best, bc, bv = 2, c2, v2\n"
        "        if c3 < bc:\n"
        "            best, bv = 3, v3\n"
        "        if best != ptr:\n"
        "            ap(move[ptr][best])\n"
        "        if b > bv:\n"
        "            ap(plus[b - bv])\n"
        "        elif b < bv:\n"
        "            ap(minus[bv - b])\n"
        "        ap('.')\n"
        "        ptr = best\n"
        "        if best == 0: v0 = b\n"
        "        elif best == 1: v1 = b\n"
        "        elif best == 2: v2 = b\n"
        "        else: v3 = b\n"
        "    if ptr > 0:\n"
        "        ap(move[ptr][0])\n"
        f"    ap({_RESET!r})\n"
        "    enc = ''.join(out)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: [
        'Brainfuck but you get to jump back to first',
        'Brainfuck with : jump-to-start instruction (+-<>[],.:) / QuickJS',
    ],
}

wrap = {K: emit_bfjf}

bad = {
    K: [
        '',
        '   no commands here   ',
        '+[+',
        '+]+',
        '<',
        '+:',
    ]
}


def register(reg):
    tests = [
        # 1. Uses ':' jump-back-to-start loop with one-time init guard to print 'ABC'
        (
            '[>+<-]+>[<->[-]]<[>>+++>>++++++[<++++++++++>-]<+++++<<<-]+>>>.+<-[<<:]',
            'ABC',
        ),
        # 2. Multiply 7 * 6 = 42 and emit decimal '42' via divmod-10 loop
        (
            '+++++++[>++++++<-]>>++++++++++<[->-[>+>>]>[+[-<+>]>+>>]<<<<<]'
            '>>>>++++++[<++++++++>-]<.<>[-]++++++[<++++++++>-]<.',
            '42',
        ),
        # 3. Use ':' once to print 'Hi' in first pass, then skip loop and emit '!\n' on second pass
        (
            '[>+<-]+>[<->[-]]<'
            '[>>++++++++[>+++++++++>+++++++++++++<<-]>.>+.<<<<:]'
            '>>>[-]<+++[>+++++++++++<-]>.[-]++++++++++.',
            'Hi!\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80046b_bfjf.js'], tests, REF)
