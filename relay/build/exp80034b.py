import json

D = '__INSERT_TABLE__'
K = 'inpro80034'


class Source(str):
    pass


_HOME = [48, 97, 88, 33, 58, 91, 123, 10]


def _make_bucket():
    b = [7] * 128
    for o in range(48, 58):
        b[o] = 0
    for o in range(97, 123):
        b[o] = 1
    for o in range(65, 91):
        b[o] = 2
    for o in range(33, 48):
        b[o] = 3
    for o in range(58, 65):
        b[o] = 4
    for o in range(91, 97):
        b[o] = 5
    for o in range(123, 127):
        b[o] = 6
    return b


_BUCKET = _make_bucket()
_PLUS = ['+' * i for i in range(129)]
_MINUS = ['-' * i for i in range(129)]
_GT = ['>' * i for i in range(8)]
_LT = ['<' * i for i in range(8)]
_HEADER = '>'.join('+' * v for v in _HOME) + '<' * (len(_HOME) - 1)


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    if not d:
        return ''
    cells = list(_HOME)
    ptr = 0
    out = []
    append = out.append
    bucket = _BUCKET
    plus = _PLUS
    minus = _MINUS
    gt = _GT
    lt = _LT
    for b in d.encode('ascii'):
        t = bucket[b]
        if t > ptr:
            append(gt[t - ptr])
            ptr = t
        elif t < ptr:
            append(lt[ptr - t])
            ptr = t
        diff = (b - cells[t]) & 255
        if diff:
            append(plus[diff] if diff <= 128 else minus[256 - diff])
            cells[t] = b
        append('.')
    for j in range(8):
        if cells[j] != _HOME[j]:
            if j > ptr:
                append(gt[j - ptr])
                ptr = j
            elif j < ptr:
                append(lt[ptr - j])
                ptr = j
            diff = (_HOME[j] - cells[j]) & 255
            append(plus[diff] if diff <= 128 else minus[256 - diff])
    if ptr:
        append(lt[ptr])
    return ''.join(out)


def emit_inpro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _HEADER + dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@INPRO_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    home_json = json.dumps(_HOME)
    bucket_json = json.dumps(_BUCKET)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const home = {home_json};\n'
        f'const bucket = {bucket_json};\n'
        'const plus = [""], minus = [""], gt = [""], lt = [""];\n'
        'for (let i = 1; i <= 128; i++) { plus.push(plus[i - 1] + "+"); minus.push(minus[i - 1] + "-"); }\n'
        'for (let i = 1; i < 8; i++) { gt.push(gt[i - 1] + ">"); lt.push(lt[i - 1] + "<"); }\n'
        'let enc = "";\n'
        'if (d.length > 0) {\n'
        '  const cells = home.slice();\n'
        '  let ptr = 0;\n'
        '  const out = [];\n'
        '  for (let i = 0; i < d.length; i++) {\n'
        '    const b = d.charCodeAt(i);\n'
        '    const t = bucket[b];\n'
        '    if (t > ptr) { out.push(gt[t - ptr]); ptr = t; }\n'
        '    else if (t < ptr) { out.push(lt[ptr - t]); ptr = t; }\n'
        '    const diff = (b - cells[t]) & 255;\n'
        '    if (diff !== 0) {\n'
        '      out.push(diff <= 128 ? plus[diff] : minus[256 - diff]);\n'
        '      cells[t] = b;\n'
        '    }\n'
        '    out.push(".");\n'
        '  }\n'
        '  for (let j = 0; j < 8; j++) {\n'
        '    if (cells[j] !== home[j]) {\n'
        '      if (j > ptr) { out.push(gt[j - ptr]); ptr = j; }\n'
        '      else if (j < ptr) { out.push(lt[ptr - j]); ptr = j; }\n'
        '      const diff = (home[j] - cells[j]) & 255;\n'
        '      out.push(diff <= 128 ? plus[diff] : minus[256 - diff]);\n'
        '    }\n'
        '  }\n'
        '  if (ptr > 0) out.push(lt[ptr]);\n'
        '  enc = out.join("");\n'
        '}\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    home_json = json.dumps(_HOME)
    bucket_json = json.dumps(_BUCKET)
    return (
        "d = '__INSERT_TABLE__'\n"
        f'home = {home_json}\n'
        f'bucket = {bucket_json}\n'
        "plus = ['+' * i for i in range(129)]\n"
        "minus = ['-' * i for i in range(129)]\n"
        "gt = ['>' * i for i in range(8)]\n"
        "lt = ['<' * i for i in range(8)]\n"
        "enc = ''\n"
        "if d:\n"
        "    cells = list(home)\n"
        "    ptr = 0\n"
        "    out = []\n"
        "    app = out.append\n"
        "    for b in d.encode('ascii'):\n"
        "        t = bucket[b]\n"
        "        if t > ptr:\n"
        "            app(gt[t - ptr]); ptr = t\n"
        "        elif t < ptr:\n"
        "            app(lt[ptr - t]); ptr = t\n"
        "        diff = (b - cells[t]) & 255\n"
        "        if diff:\n"
        "            app(plus[diff] if diff <= 128 else minus[256 - diff])\n"
        "            cells[t] = b\n"
        "        app('.')\n"
        "    for j in range(8):\n"
        "        if cells[j] != home[j]:\n"
        "            if j > ptr:\n"
        "                app(gt[j - ptr]); ptr = j\n"
        "            elif j < ptr:\n"
        "                app(lt[ptr - j]); ptr = j\n"
        "            diff = (home[j] - cells[j]) & 255\n"
        "            app(plus[diff] if diff <= 128 else minus[256 - diff])\n"
        "    if ptr:\n"
        "        app(lt[ptr])\n"
        "    enc = ''.join(out)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: ['InPro', 'Brainfuck derivative with [...] acting as single-pass if (*p != 0) conditional blocks / QuickJS'],
}

wrap = {K: emit_inpro}

bad = {
    K: [
        '+[+.',
        '+].',
        '<',
        'hello world without commands',
    ]
}


def register(reg):
    tests = [
        (
            '++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++[+.+.+.]',
            'CDE',
        ),
        (
            '+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++'
            '[>++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++.<]'
            '>>[+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++.]<<.',
            'BA',
        ),
        (
            emit_inpro('X__INSERT_TABLE__Z').replace(D, dyn('123')),
            'X123Z',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80034b_inpro.js'], tests, 'https://esolangs.org/wiki/InPro')
