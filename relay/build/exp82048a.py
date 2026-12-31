D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_str(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_qbot(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('qbot wrapper requires trailing LF')
    esc = _escape_c_str(raw[:-1])
    return _make_source(raw, f'cout "{esc}"\n', 'qbot82048')


def emit_like(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    esc = (
        raw.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('$', '\\$')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )
    return _make_source(raw, f'~ "{esc}"\n', 'like82048')


def emit_drunk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DrunkLang wrapper requires trailing LF')
    esc = _escape_c_str(raw[:-1])
    return _make_source(raw, f'drink "{esc}"; shout;\n', 'drunk82048')


def emit_butterfly(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('butterfly wrapper requires trailing LF')
    esc = _escape_c_str(raw[:-1])
    return _make_source(raw, f'print "{esc}";\n', 'butterfly82048')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'qbot82048': emit_qbot,
    'like82048': emit_like,
    'drunk82048': emit_drunk,
    'butterfly82048': emit_butterfly,
}


# -----------------------------------------------------------------------------
# Controls: qbot
# -----------------------------------------------------------------------------

_QBOT_DEUTSCH = """\
cdef results ; []

note constant f
cdef f ; lambda x: 1
jump check

note balanced f
cdef f ; lambda x: x
jump check

cout results
halt

mark check
qset tensorProd(comp[0], hada[1])
gate hadamardGate ; 0
gate simonsGate(2, f)
gate hadamardGate ; 0
meas tmp ; comp ; 0
pydo results.append("constant" if np_isclose(tmp.probs[0], 1.0) else "balanced")
retr
"""

_QBOT_SUPERDENSE_PROB = """\
cdef results ; []
cdef index ; 0

mark loop
qset bell[0]
gate pauliXGate ; 0 ; [] ; (index & 0b01) != 0
gate pauliZGate ; 0 ; [] ; (index & 0b10) != 0
meas res ; bell
pydo results.append([round(p, 4) for p in res.probs])
cdef index ; index + 1
cjmp loop ; index < 4

cdef x ; ProbVal([0.5, 0.5], [1, 3])
cdef y ; x + 4
cout f"{results}:{y.values}:{y.typeString()}"
"""

_QBOT_KICKBACK_QFT = """\
cdef vals ; []
qset tensorProd(comp[0], hada[0])
gate hadamardGate ; 0
gate pauliXGate ; 1 ; 0
gate hadamardGate ; 0
peek pk ; comp ; 0
meas ms ; comp ; 0
pydo vals.append(1 if np_isclose(pk[0], 1.0) else -1)
pydo vals.append(1 if np_isclose(ms[0], 1.0) else -1)

qset tensorProd(comp[0], comp[1])
swap 0 ; 1
meas sw0 ; comp ; 0
disc 0
meas d1 ; comp
qset tensorProd(comp[0], comp[0])
gate qftGate(2)
meas qf0 ; comp ; 0
cout f"{vals}:{[round(p, 4) for p in sw0.probs]}:{[round(p, 4) for p in d1.probs]}:{[round(p, 4) for p in qf0.probs]}"
"""


# -----------------------------------------------------------------------------
# Controls: like
# -----------------------------------------------------------------------------

_LIKE_TEMPLATES_LOOPS = """\
`` card(name role)
[$name:$role]
``
items = [alpha beta]
@ $items {
    ` $_k=$_v
}
` $card(Ada Lead)
"""

_LIKE_CLOSURES_PIPE = """\
make = (prefix) {
    (p1 p2 p3) {
        ~ "$prefix:"
        ` $p1 ? $p2 % $p3
    }
}
fn = $make(OUT)
$fn([] YES NO)
csv = "red,green,blue"
parts = $csv | split(',')
` len($parts)
"""

_LIKE_JSON_ARITH = """\
raw = '{"env":"prod","n":7}'
cfg = :< json $raw
total = 2 + 3
obj = { mode: $cfg.env sum: $total }
~ :> json $obj
` ""
` 9 > 4
"""


# -----------------------------------------------------------------------------
# Controls: DrunkLang
# -----------------------------------------------------------------------------

_DRUNK_FACTORIAL = """\
toast factorial(n) {
    drink 1;
    pour acc;
    round n {
        drink acc;
        tab; drink 1; refill;
        buy_round;
        pour acc;
    }
    go_home acc;
}
raise factorial(6);
shout;
"""

_DRUNK_LOOP_BRANCH = """\
drink 0; pour sum;
round {
    tab; drink 1; refill; pour i;
    drink i; drink 6; stronger;
    if_sober {
        cut_off;
    }
    drink i; drink 2; tip; nah;
    if_sober {
        next_round;
    }
    drink sum; drink i; refill; pour sum;
}
drink "odd="; drink sum; mix; shout;
"""

_DRUNK_ARITH_STACK = """\
drink 187; drink 4; split_bill;
drink 187; drink 4; tip;
cheers;
sip; puke;
shout;
drink 3.5; drink -1.5; refill; shout;
drink 99; double; hangover;
last_call;
drink 999; shout;
"""


# -----------------------------------------------------------------------------
# Controls: butterfly
# -----------------------------------------------------------------------------

_BFY_REACTIVE = """\
let price = 20;
let quantity = 3;
bind total = price * quantity;
when total {
    print "new total:", total;
}
quantity = 5;
price = price + 5;
"""

_BFY_DIAMOND = """\
let x = 2;
bind a = x + 1;
bind b = x * 3;
bind s = a + b;
when s {
    print "sum=", s, "a=", a, "b=", b;
}
x = 2;
x = 5;
"""

_BFY_CASCADE = """\
let temp = 20;
let alerts = 0;
bind hot = temp >= 30;
bind status = "hot=" + "yes";
when hot {
    if hot {
        alerts = alerts + 1;
    }
}
when alerts {
    print status, alerts;
}
temp = 25;
temp = 35;
temp = 35;
"""


SPECS = {
    'qbot82048': (
        'qbot',
        'Quantum & probabilistic computing DSL with qubit register, gates, bases, ProbVal / CPython WASI',
        'https://github.com/PrinceOfPuppers/qbot',
        [
            (_QBOT_DEUTSCH, "['constant', 'balanced']\n"),
            (_QBOT_SUPERDENSE_PROB, "[[1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0]]:[5, 7]:ProbVal<int>\n"),
            (_QBOT_KICKBACK_QFT, "[1, 1]:[0.0, 1.0]:[1.0, 0.0]:[0.5, 0.5]\n"),
            (
                emit_qbot('a"b\\c;d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c;d\nZ\n',
            ),
        ],
        [
            'unknownop 123\n',
            'cdef 123 ; 456\n',
            'cout undefined_symbol\n',
            'meas res ; comp ; [0, 1]\n',
        ],
    ),
    'like82048': (
        'like',
        'Template & scripting language with closures, loops, pipes, interpolation, JSON / CPython WASI',
        'https://github.com/beysed/like',
        [
            (_LIKE_TEMPLATES_LOOPS, '0=alpha\n1=beta\n[Ada:Lead]\n'),
            (_LIKE_CLOSURES_PIPE, 'OUT:NO\n3\n'),
            (_LIKE_JSON_ARITH, '{"mode": "prod", "sum": 5}\nTRUE\n'),
            (
                emit_like('a"b\\c$d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c$d\nZ\n',
            ),
        ],
        [
            '` $missing_var\n',
            '~ "unterminated\n',
            'a = { bad_obj\n',
            '#include "./missing.like"\n',
        ],
    ),
    'drunk82048': (
        'DrunkLang',
        'Party-themed stack language with toasts, rounds, conditionals, and --sober mode / CPython WASI',
        'https://github.com/qeekuu/DrunkLang',
        [
            (_DRUNK_FACTORIAL, '720\n'),
            (_DRUNK_LOOP_BRANCH, 'odd=9\n'),
            (_DRUNK_ARITH_STACK, '46\n3\n2\n'),
            (
                emit_drunk('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'drink 007; shout;\n',
            'drink 5drink; shout;\n',
            'drink 10; drink 0; split_bill; shout;\n',
            'drink 1\n',
        ],
    ),
    'butterfly82048': (
        'butterfly',
        'Reactive language with let source cells, bind derived cells, and when observers / CPython WASI',
        'https://github.com/xbkh/butterfly',
        [
            (_BFY_REACTIVE, 'new total: 100\nnew total: 125\n'),
            (_BFY_DIAMOND, 'sum= 21 a= 6 b= 15\n'),
            (_BFY_CASCADE, 'hot=yes 1\n'),
            (
                emit_butterfly('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'let a = 1; bind b = a * 2; b = 5;\n',
            'let a = 1; print missing;\n',
            'let a = 10 / 0;\n',
            'let a = "unterminated;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82048a.py', k], tests, ref)
