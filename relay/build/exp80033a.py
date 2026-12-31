import json

D = '__INSERT_TABLE__'
KEY = 'livingfish80033'
NAME = 'Livingfish'
REF = 'https://esolangs.org/wiki/Livingfish'


class Source(str):
    pass


def dyn(d, k=KEY):
    assert isinstance(d, str) and d.isascii(), 'Livingfish payload must be ASCII'
    return ''.join(f'm{ch}o' for ch in d)


def emit_livingfish(raw):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ exactly once'
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right) + 'h'
    res = Source(body)
    res.raw = raw
    res.k = KEY
    return res


def _slot(t):
    m = '@@LF_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    return (
        f'const d = {json.dumps(D)};\n'
        f'std.out.puts({json.dumps(left)});\n'
        'for (let i = 0; i < d.length; i += 4096) {\n'
        '  let s = "";\n'
        '  const end = Math.min(i + 4096, d.length);\n'
        '  for (let j = i; j < end; j++) s += "m" + d[j] + "o";\n'
        '  std.out.puts(s);\n'
        '}\n'
        f'std.out.puts({json.dumps(right)});\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f'd = {json.dumps(D)}\n'
        "enc = ''.join('m' + c + 'o' for c in d)\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


labels = {
    KEY: [
        NAME,
        'Deadfish-derived golfing language with a/x/y registers, stack, char/int I/O, and postfix f/l/w control flow / QuickJS',
    ]
}

wrap = {KEY: emit_livingfish}

TESTS = [
    (
        'mHomeomlomlomoom omwomoomromlomdom!oh',
        'Hello world!',
    ),
    (
        'ixwx16<[fx15%0=[mFomBo]lfx5%0=[mBo]lfx3%0=[mFo]l[ox]m,oix]h',
        '1,2,F,4,B,F,7,8,F,B,11,F,13,14,FB,',
    ),
    (
        'iiisdso u m:o px ox m-o dx dx sx ox h',
        '64:64-3844',
    ),
    (
        'n iy fa0=[fy1=[mYo]l[mNo]] m\no',
        'Y\n',
    ),
]

bad = {
    KEY: [
        '',
        'wx10<[',
        'o]',
        'px',
        'wx0/[o]h',
        'm',
        '@',
    ]
}


def register(reg):
    reg(KEY, 'qjs', ['--std', '--script', '/tools/exp80033a_livingfish.js'], TESTS, REF)
