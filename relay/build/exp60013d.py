import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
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
            out.append('\\x%02x' % o)
        else:
            out.append(ch)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'op main()\n  syntax = format("%s%s%s", {_qstr(left)}, "{D}", {_qstr(right)})\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def _slot(s):
    tok = '@TBL@'
    while tok in s:
        tok = '@' + tok + '@'
    return tok


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"const d = {json.dumps(D)};\nstd.out.puts({tpl}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"d = {json.dumps(D)}\nprint({tpl}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    'nml60013': ['nML', '1991 Freericks TU Berlin ISA formalism (modes, ops, RTL action, format) / C17 WASI'],
}

tests = [
    (
        'type word = card(32)\n'
        'type ridx = card(5)\n'
        'reg GPR[32, word]\n'
        'mode REG(i: ridx) = GPR[i]\n'
        '  syntax = format("R%d", i)\n'
        '  image = format("%5b", i)\n'
        'op add(d: REG, s: REG)\n'
        '  syntax = format("ADD %s, %s", d.syntax, s.syntax)\n'
        '  image = format("0001%s%s", d.image, s.image)\n'
        'op main()\n'
        '  syntax = format("%s|%s", add(REG(3), REG(5)).syntax, add(REG(3), REG(5)).image)\n',
        'ADD R3, R5|00010001100101',
    ),
    (
        'type byte = card(8)\n'
        'reg R[4, byte]\n'
        'mode REG(i: card(2)) = R[i]\n'
        '  syntax = format("R%d", i)\n'
        '  image = format("%2b", i)\n'
        'op load(d: REG, v: byte)\n'
        '  action = { d = v; }\n'
        'op add(d: REG, s: REG)\n'
        '  action = { d = d + s; }\n'
        'op main()\n'
        '  action = {\n'
        '    load(REG(1), 250).action;\n'
        '    load(REG(2), 10).action;\n'
        '    add(REG(1), REG(2)).action;\n'
        '  }\n'
        '  syntax = format("%d", R[1])\n',
        '4',
    ),
    (
        'type word = card(16)\n'
        'mem M[16, word]\n'
        'reg ACC[word]\n'
        'op main()\n'
        '  action = {\n'
        '    M[2] = 6;\n'
        '    M[3] = 7;\n'
        '    if M[2] < M[3] then\n'
        '      ACC = M[2] * M[3];\n'
        '    else\n'
        '      ACC = 0;\n'
        '    endif;\n'
        '  }\n'
        '  syntax = format("%d=%x", ACC, ACC)\n',
        '42=2a',
    ),
    (
        'type sbyte = int(8)\n'
        'reg A[sbyte]\n'
        'op main()\n'
        '  action = { A = 120 + 20; }\n'
        '  syntax = format("%d", A)\n',
        '-116',
    ),
]

bad = {
    'nml60013': [
        'type word = card(32)\n',
        'reg X[4, missing_type]\nop main() syntax = "ok"\n',
        'op main() syntax =\n',
        'op f(a: card(4)) syntax = format("%d", a)\nop main() syntax = f()\n',
    ]
}

wrap = {'nml60013': emit}


def register(reg):
    reg('nml60013', 'exp60013d', [], tests, 'www6.in.tum.de/Main/Publications/Freericks1991a.pdf')
