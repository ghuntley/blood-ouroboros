import json

D = '__INSERT_TABLE__'
KEY = 'version67014'
NAME = 'Version'
REF = 'https://catseye.tc/distribution/Version_distribution'


class Source(str):
    pass


def _emit_segment(s, out):
    if not s:
        return
    parts = s.split('\n')
    last = len(parts) - 1
    for i, piece in enumerate(parts):
        if piece:
            n = len(piece)
            if n <= 65536:
                out.append('0:OUTPUT="' + piece + '"\n')
            else:
                for off in range(0, n, 65536):
                    out.append('0:OUTPUT="' + piece[off:off + 65536] + '"\n')
        if i < last:
            out.append('0:OUTPUT=EOL\n')


def emit_version(raw):
    assert raw.count(D) == 1
    assert raw.isascii()
    left, right = raw.split(D)
    out = []
    _emit_segment(left, out)
    out.append('0:OUTPUT="' + D + '"\n')
    _emit_segment(right, out)
    out.append('0:IGNORE="*"\n')
    text = ''.join(out)
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = KEY
    return res


def dyn(d, k=None):
    return d.replace('\n', '"\n0:OUTPUT=EOL\n0:OUTPUT="')


def _slot(t):
    m = '@SLOT@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        "const enc = d.split('\\n').join('\"\\n0:OUTPUT=EOL\\n0:OUTPUT=\"');\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "enc = d.replace('\\n', '\"\\n0:OUTPUT=EOL\\n0:OUTPUT=\"')\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


TESTS = [
    (
        'HELLO: OUTPUT = "Hello, "\n'
        'WORLD: OUTPUT = "world!"\n'
        'DONE: OUTPUT = EOL\n'
        'DONE: IGNORE = "*"\n',
        'Hello, world!\n',
    ),
    (
        'Ignorance-space countdown loop\n'
        'I: COUNT = "3"\n'
        '0: IGNORE = "I"\n'
        '0: OUTPUT = COUNT\n'
        '0: OUTPUT = ","\n'
        '0: COUNT = PRED COUNT\n'
        '0: FOO = COUNT\n'
        '0: CAT = "|I"\n'
        '0: IGNORE = FOO\n',
        '3,2,1,',
    ),
    (
        'String operators plus PUT/GET associative array\n'
        'A: KEY = "box"\n'
        'A: KEY = "42"\n'
        'A: PUT = "_alpha"\n'
        'A: KEY = "99"\n'
        'A: GET = "_alpha"\n'
        'A: S = CHOP POP "xHELLOy"\n'
        'A: OUTPUT = S\n'
        'A: OUTPUT = ":"\n'
        'A: OUTPUT = LEN S\n'
        'A: OUTPUT = ":"\n'
        'A: OUTPUT = SUCC KEY\n'
        'A: OUTPUT = EOL\n'
        'A: IGNORE = "*"\n',
        'HELLO:5:43\n',
    ),
    (
        'Wildcard ? and | ignorance matching + DUANE default CAT\n'
        'INIT: CAT = "ok"\n'
        'INIT: IGNORE = "INIT|SKIP?"\n'
        'SKIP1: OUTPUT = "NO1"\n'
        'SKIPA: OUTPUT = "NO2"\n'
        'KEEP12: OUTPUT = DUANE\n'
        'KEEP12: OUTPUT = EOL\n'
        'KEEP12: IGNORE = "*"\n',
        'ok\n',
    ),
    (
        emit_version('a"b\\c\r\nd\n\x00\x7f__INSERT_TABLE__end\n').replace(D, 'Z'),
        'a"b\\c\r\nd\n\x00\x7fZend\n',
    ),
]

bad = {
    KEY: [
        'comment line with no colon anywhere\n',
        '0: BAD INSTRUCTION WITHOUT EQUALS\n',
        '0: OUTPUT = BOGUSFN "x"\n',
        '0: OUTPUT = PRED "not_an_int"\n',
    ]
}

labels = {
    KEY: [
        NAME,
        "Chris Pressey's ignorance-space language (irregular-expression IGNORE, PUT/GET/CAT, PRED/SUCC/CHOP/POP/LEN, OUTPUT/EOL) / CPython WASI",
    ]
}

wrap = {KEY: emit_version}


def register(reg):
    reg(KEY, 'python', ['-B', '/tools/exp670_a14_exp67014a.py', KEY], TESTS, REF)
