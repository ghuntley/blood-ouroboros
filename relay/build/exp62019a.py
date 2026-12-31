import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    return json.dumps(s, ensure_ascii=True)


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


def emit_lasp(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'io:put_chars({_qstr(left)}).\nio:put_chars("{D}").\nio:put_chars({_qstr(right)}).\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_metaasm(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'$OUT {_qstr(left)}\n$OUT "{D}"\n$OUT {_qstr(right)}\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_padl1(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'PRINT {_qstr(left)}, "{D}", {_qstr(right)};\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_qunity(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'print({_qstr(left)}, "{D}", {_qstr(right)})\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


labels = {
    'lasp62019': ['lasp', '2015 Meiklejohn & Van Roy CRDT distributed dataflow language (OR-Set, counters, map/union) / CPython WASI'],
    'metaasm62019': ['Meta-Assembler', '1977 UNIVAC 1100 MASM ($PROC, $FORM bitfields, $DO, $IF, $EQU) / CPython WASI'],
    'padl162019': ['PADL-1', '1978 Rochester Constructive Solid Geometry (BLOCK, CYL, SPHERE, UNION, DIFF, INTER) / CPython WASI'],
    'qunity62019': ['Qunity', '2022 Voichick et al. unified quantum+classical language (had, ctrl, phase kickback) / CPython WASI'],
}

tests = {
    'lasp62019': [
        (
            'S = lasp:declare("my_set", state_orset).\n'
            'lasp:update(S, {add, 10}, nodeA).\n'
            'lasp:update(S, {add, 20}, nodeB).\n'
            'lasp:update(S, {rmv, 10}, nodeA).\n'
            'V = lasp:query(S).\n'
            'io:format("~p~n", [V]).\n',
            '[20]\n',
        ),
        (
            'C = lasp:declare("hits", state_pncounter).\n'
            'lasp:update(C, increment, a1).\n'
            'lasp:update(C, increment, a2).\n'
            'lasp:update(C, increment, a1).\n'
            'lasp:update(C, decrement, a2).\n'
            'V = lasp:read(C, 2).\n'
            'io:format("hits=~p", [V]).\n',
            'hits=2',
        ),
        (
            'A = lasp:declare("a", state_orset).\n'
            'B = lasp:declare("b", state_orset).\n'
            'C = lasp:declare("c", state_orset).\n'
            'M = lasp:declare("m", state_orset).\n'
            'lasp:update(A, {add, 3}, n1).\n'
            'lasp:update(B, {add, 4}, n2).\n'
            'lasp:union(C, A, B).\n'
            'lasp:map(M, C, fun(X) -> X * 10 end).\n'
            'R = lasp:query(M).\n'
            'io:format("~p", [R]).\n',
            '[30, 40]',
        ),
    ],
    'metaasm62019': [
        (
            '$FORM INSTR f:6, j:4, a:4, x:4, u:18\n'
            '$EQU CLA 1\n'
            'INSTR CLA, 0, 2, 1, 7\n',
            '010041000007\n',
        ),
        (
            '$EQU SUM 0\n'
            '$DO I = 1, 4\n'
            '$EQU SUM SUM + I\n'
            '$END\n'
            '$PRINT "S=", SUM\n',
            'S=10',
        ),
        (
            '$PROC PAIR(X, Y)\n'
            '$IF X > Y\n'
            '$PRINT X - Y\n'
            '$ELSE\n'
            '$PRINT Y - X\n'
            '$END\n'
            '$END\n'
            'PAIR 9, 3\n'
            '$OUT ":"\n'
            'PAIR 2, 7\n',
            '6:5',
        ),
    ],
    'padl162019': [
        (
            'BASE = BLOCK 10 10 5;\n'
            'HOLE = TRANSLATE 5 5 0 CYL 2 6;\n'
            'PART = BASE DIFF HOLE;\n'
            'PRINT IN(PART, 1, 1, 2), ",", IN(PART, 5, 5, 2);\n',
            '1,0',
        ),
        (
            'A = BLOCK 4 4 4;\n'
            'B = TRANSLATE 2 2 2 BLOCK 4 4 4;\n'
            'U = A UNION B;\n'
            'I = A INTER B;\n'
            'PRINT BBOX(U), "|", BBOX(I);\n',
            '(0,0,0)-(6,6,6)|(2,2,2)-(4,4,4)',
        ),
        (
            'S = SPHERE 3;\n'
            'PRINT IN(S, 1, 2, 2), IN(S, 3, 3, 3);\n',
            '10',
        ),
    ],
    'qunity62019': [
        (
            'const0(b) ..= 0\n'
            'ident(b) ..= b\n'
            'deutsch(f) ..= let x = (0 |> had) in (ctrl (f x). 0 -> x. 1 -> (x |> gphaseBit(pi)).) |> had\n'
            'print(measure(deutsch(const0)), measure(deutsch(ident)))\n',
            '01',
        ),
        (
            'flip(q) ..= q |> not |> had |> z |> had\n'
            'print(measure(flip(0)), measure(flip(1)))\n',
            '01',
        ),
        (
            'print(prob1(0 |> had))\n',
            '0.5',
        ),
    ],
}

bad = {
    'lasp62019': ['C = lasp:declare("c", state_gcounter).\nlasp:read(C, 5).\n', 'lasp:unknown(1).'],
    'metaasm62019': ['$DO 3\n$PRINT "unclosed"', 'BOGUS 1, 2'],
    'padl162019': ['A = BLOCK 1 1 1\n', 'PRINT IN(MISSING, 0, 0, 0);'],
    'qunity62019': ['print(unknown_sym)', 'ctrl 0. 0 -> 1.'],
}

refs = {
    'lasp62019': 'lasp-lang.org',
    'metaasm62019': 'bitsavers.org/pdf/univac/1100/asm/UP-8453_MASM_Programmers_Ref_1977.pdf',
    'padl162019': 'pldb.io/concepts/padl-1.html',
    'qunity62019': 'arxiv.org/abs/2204.12384',
}

wrap = {
    'lasp62019': emit_lasp,
    'metaasm62019': emit_metaasm,
    'padl162019': emit_padl1,
    'qunity62019': emit_qunity,
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp62019a.py', k], tests[k], refs[k])
