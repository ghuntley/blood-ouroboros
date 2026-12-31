import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127: out.append('\\x%02x' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'---- MODULE Emit ----\n'
        f'EXTENDS TLC\n'
        f'Out == PrintT({_qstr(pre)}) /\\ PrintT("{D}") /\\ PrintT({_qstr(post)})\n'
        f'====\n'
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"const d='{D}';\nstd.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"d='{D}'\nprint({repr(s)}.replace({repr(mark)},d),end='')\n"


wrap = {'tlaplus69006': emit}
labels = {
    'tlaplus69006': [
        'TLA+',
        'Leslie Lamport Temporal Logic of Actions (MODULE, VARIABLES, Init/Next, quantifiers, TLC PrintT) / Python WASM',
    ]
}
tests = [
    (
        '---- MODULE Counter ----\n'
        'EXTENDS Integers, TLC\n'
        'VARIABLES x\n'
        'Init == x = 0\n'
        'Next == x < 5 /\\ x\' = x + 1\n'
        'Inv == x >= 0 /\\ x <= 5\n'
        'Out == PrintT("X=") /\\ PrintT(x)\n'
        '====\n',
        'X=5',
    ),
    (
        '---- MODULE SetsAndSeqs ----\n'
        'EXTENDS Integers, Sequences, TLC\n'
        'S == {n \\in 1..6 : n % 2 = 0}\n'
        'T == <<10, 20, 30>>\n'
        'Out ==\n'
        '  /\\ PrintT(Cardinality(S))\n'
        '  /\\ PrintT(":")\n'
        '  /\\ PrintT(T[2] + Len(T))\n'
        '====\n',
        '3:23',
    ),
    (
        '---- MODULE Quant ----\n'
        'EXTENDS Integers, TLC\n'
        'OK == \\A x \\in 1..4 : \\E y \\in 1..16 : y = x * x\n'
        'Out == PrintT(IF OK THEN "VERIFIED" ELSE "FAIL")\n'
        '====\n',
        'VERIFIED',
    ),
    (emit('tla:' + D).replace(D, 'ok'), 'tla:ok'),
]
bad = {
    'tlaplus69006': [
        '---- MODULE Bad1 ----\nEXTENDS Integers\nVARIABLES x\nInit == x = 10\nInv == x < 5\n====\n',
        '---- MODULE Bad2 ----\nEXTENDS Integers\nASSUME 1 = 2\n====\n',
        '---- MODULE Bad3 ----\nEXTENDS Integers\nOut == 1 \\div 0\n====\n',
    ]
}


def register(reg):
    reg(
        'tlaplus69006',
        'python',
        ['-B', '/tools/exp69006b.py', 'tlaplus69006'],
        tests,
        'lamport.azurewebsites.net/tla/tla.html',
    )
