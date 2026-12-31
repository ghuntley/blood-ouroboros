import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1, k
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1, k
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_starq_piece(s):
    return (
        s.replace('\\', '\\\\')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _starq_emit_str(parts, s):
    if not s:
        return
    segs = s.split('"')
    for idx, seg in enumerate(segs):
        if seg:
            for ch in _chunk(seg):
                parts.append('[10]=(1,"' + _esc_starq_piece(ch) + '")\n[9]=(1)\n')
        if idx + 1 < len(segs):
            parts.append('[10]=(1,\'"\')\n[9]=(1)\n')


def emit_starq(raw):
    left, right = raw.split(D)
    parts = []
    _starq_emit_str(parts, left)
    parts.append('[10]=(1,"' + D + '")\n[9]=(1)\n')
    _starq_emit_str(parts, right)
    parts.append('[11]=(1)\n')
    return _make_source(raw, ''.join(parts), 'starq80041')


def emit_pn(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('P"' + _esc_dq(ch) + '",end="");\n')
    parts.append('P"' + D + '",end="");\n')
    for ch in _chunk(right):
        parts.append('P"' + _esc_dq(ch) + '",end="");\n')
    return _make_source(raw, ''.join(parts), 'pn80041')


def _pepsi_emit_str(parts, s):
    if not s:
        return
    # Split occurrences of 'Glass' across 'Gla' / 'ss' so ' Glass\n' terminator never appears in payload
    segs = s.split('Glass')
    for idx, seg in enumerate(segs):
        if idx > 0:
            seg = 'ss' + seg
        if idx + 1 < len(segs):
            seg = seg + 'Gla'
        if seg:
            parts.append('In ' + seg + ' Glass\n')


def emit_pepsi(raw):
    left, right = raw.split(D)
    parts = []
    _pepsi_emit_str(parts, left)
    parts.append('In ' + D + ' Glass\n')
    _pepsi_emit_str(parts, right)
    parts.append('Pep\n')
    return _make_source(raw, ''.join(parts), 'pepsi80041')


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    slot = '@@EXP80041_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    return (
        f'const d = {json.dumps(D)};\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    slot = '@@EXP80041_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    return (
        f'd = {json.dumps(D)}\n'
        f'print({json.dumps(body)}.replace({json.dumps(slot)}, d), end="")\n'
    )


wrap = {
    'starq80041': emit_starq,
    'pn80041': emit_pn,
    'pepsi80041': emit_pepsi,
}

SPECS = {
    'starq80041': (
        "*'",
        "Register-based opcode language ([0]=(a)..[22]=(a), *n*, ', #n:, {...} blocks) / CPython WASI",
        'esolangs.org/wiki/%2A%27',
        [
            # Control 1: Spec Hello World using *n* repetition, [22] nested eval, and [13] increment
            (
                '[10]=(1,H)\n[10]=(2,e)\n[10]=(3,l)\n[10]=(4,l)\n[10]=(5,o)\n'
                '[10]=(6,,)\n[10]=(7, )\n[10]=(8,w)\n[10]=(9,o)\n[10]=(10,r)\n'
                '[10]=(11,l)\n[10]=(12,d)\n[10]=(13,!)\n[10]=(14,1)\n'
                '*13*[9]=([22]=(14))[13]=(14)\n'
                '[10]=(14,1)\n'
                '*13*[11]=([22]=(14))[13]=(14)\n'
                '[11]=(14)\n'
                '[10]=(1,\\n)\n[9]=(1)\n[11]=(1)\n',
                'Hello, world!\n',
            ),
            # Control 2: Arithmetic, [18] loop, [19] conditional block, and #n: jump
            (
                '[10]=(1,1)\n'
                '[10]=(2,5)\n'
                '[10]=(3,1)\n'
                '[6]=(3,1,3)\n'
                '[13]=(1)\n'
                '[14]=(2)\n'
                '#4:[21]=(2,0)\n'
                '[19]=(3,120,false,nil){[10]=(4,"OK:")[9]=(4)}{[10]=(4,"NO:")[9]=(4)}\n'
                '[9]=(3)\n',
                'OK:120',
            ),
            # Control 3: String concatenation [2]/[3], apostrophe skip ', and input #@input
            (
                '#@input 41\n'
                '[0]=(1)\n'
                '[10]=(2,"lane=")\n'
                '[3]=(1,2)\n'
                "*3*'[9]=(1)\n",
                'lane=41lane=41',
            ),
            # Control 4: Round-trip table emission with quotes, backslashes, and newlines
            (
                emit_starq('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '[99]=(1)\n',
            '[18]=(1){\n[9]=(1)\n',
        ],
    ),
    'pn80041': (
        'Pn',
        'Python variant with C-style { } blocks, ; terminators and A-Z keyword/builtin shorthands / CPython WASI',
        'esolangs.org/wiki/Pn',
        [
            # Control 1: Function definition, for-range loop, return, and print
            (
                'D fib(n){a,b=0,1;F _ B R n){a,b=b,a+b;}X a;}P fib(10));',
                '55\n',
            ),
            # Control 2: if/elif/else, dict literal {}, and logical A/N/O operators
            (
                'm={"a":2,"b":5};F k B ["a","b","c"]{I k B m A N m[k]==5{P k,m[k],sep="=");}J k B m O k=="z"{P"FIVE");}E{P"MISS");}}',
                'a=2\nFIVE\nMISS\n',
            ),
            # Control 3: list/len/int/str shorthands and while/break/continue
            (
                'i=0;acc=K);W i<6{i+=1;I i==3{Z;}I i==5{Q;}acc.append(H G i)*10));}P M acc),",".join(acc));',
                '3 10,20,40\n',
            ),
            # Control 4: Round-trip table emission with quotes, backslashes, and newlines
            (
                emit_pn('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'I 1{P"unclosed");',
            'if True:\n    print(1)\n',
        ],
    ),
    'pepsi80041': (
        'Pepsi in a Coca-Cola Glass',
        'Command-based esolang with In _ Glass output, Col self-modifying restart, a/A 99 Bottles, Coc binary input, and mandatory Pep halt / CPython WASI',
        'esolangs.org/wiki/Pepsi_in_a_Coca-Cola_Glass',
        [
            # Control 1: Spec Hello World
            (
                'In Hello World! Glass\nPep\n',
                'Hello World!',
            ),
            # Control 2: Self-modifying Col restart (removes Col and restarts from top)
            (
                'In A Glass\nCol\nIn B Glass\nPep\n',
                'AAB',
            ),
            # Control 3: Binary input Coc + multiline In _ Glass
            (
                '#@input Hi\nCoc\nIn : Glass\nIn GlassGlass Glass\nPep\n',
                '0100100001101001:GlassGlass',
            ),
            # Control 4: Round-trip table emission with quotes, backslashes, newlines, and Glass
            (
                emit_pepsi('a"b\\c\ndGlass\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\ndGlass\nZ',
            ),
        ],
        [
            'In MissingPep Glass\n',
            'BogusCommand\nPep\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80041a.py', k], tests, ref)
