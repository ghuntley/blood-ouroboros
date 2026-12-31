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


def emit_lm3(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'MODULE Emit;\nBEGIN\n  WRITE({_qstr(left)}, "{D}", {_qstr(right)});\nEND Emit.\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_lucy(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'print({_qstr(left)}, "{D}", {_qstr(right)});\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_netl(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'PRINT {_qstr(left)}, "{D}", {_qstr(right)}\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_patchwork(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'PRINT {_qstr(left)}, "{D}", {_qstr(right)}\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


labels = {
    'lm362019': ['LM3', '1991 DEC SRC Kevin D. Jones Larch/Modula-3 behavioral interface specs (REQUIRES, MODIFIES, ENSURES) / QuickJS'],
    'lucy62019': ['Lucy', 'Matthew Phillips lucylang finite state machine / statechart DSL (machine, state, =>, guard) / QuickJS'],
    'netl62019': ['NETL', '1977-1979 MIT Scott Fahlman semantic network & parallel marker-passing KR (*IS-A, *CANCEL) / QuickJS'],
    'patchwork62019': ['Patchwork', '1986 Barzel & Salesin restricted static dataflow interpreter (MODULE, NODE, CONNECT, BIND) / QuickJS'],
}

tests = {
    'lm362019': [
        (
            'INTERFACE Bank;\n'
            '  VAR bal: INTEGER := 10;\n'
            '  PROCEDURE Deposit(amt: INTEGER);\n'
            '    REQUIRES amt > 0;\n'
            '    MODIFIES bal;\n'
            '    ENSURES bal\' = pre(bal) + amt;\n'
            'END Bank.\n'
            'MODULE Bank;\n'
            '  PROCEDURE Deposit(amt: INTEGER) = BEGIN bal := bal + amt; END Deposit;\n'
            'BEGIN\n'
            '  Deposit(32);\n'
            '  WRITE(bal);\n'
            'END Bank.\n',
            '42',
        ),
        (
            'INTERFACE ReadOnly;\n'
            '  VAR x: INTEGER := 7;\n'
            '  PROCEDURE Double(v: INTEGER): INTEGER;\n'
            '    REQUIRES v >= 0;\n'
            '    MODIFIES NOTHING;\n'
            '    ENSURES x\' = pre(x);\n'
            'END ReadOnly.\n'
            'MODULE ReadOnly;\n'
            '  PROCEDURE Double(v: INTEGER): INTEGER = BEGIN RETURN v * 2; END Double;\n'
            'BEGIN\n'
            '  WRITE(Double(9));\n'
            'END ReadOnly.\n',
            '18',
        ),
        (
            'MODULE Simple;\n'
            '  VAR a: INTEGER := 5;\n'
            'BEGIN\n'
            '  IF a > 3 THEN WRITE("OK"); ELSE WRITE("NO"); END;\n'
            'END Simple.\n',
            'OK',
        ),
    ],
    'lucy62019': [
        (
            'machine light {\n'
            '  initial red;\n'
            '  state red { timer => green; }\n'
            '  state green { timer => yellow; }\n'
            '  state yellow { timer => red; }\n'
            '}\n'
            'send(light, timer);\n'
            'print(state(light), "->");\n'
            'send(light, timer);\n'
            'print(state(light));\n',
            'green->yellow',
        ),
        (
            'machine counter {\n'
            '  context n = 0;\n'
            '  initial idle;\n'
            '  state idle {\n'
            '    inc => idle { n = n + 1; };\n'
            '    done => finished [n >= 2] { print("N=", n); };\n'
            '  }\n'
            '  state finished {}\n'
            '}\n'
            'send(counter, inc);\n'
            'send(counter, done);\n'
            'send(counter, inc);\n'
            'send(counter, done);\n',
            'N=2',
        ),
        (
            'machine door {\n'
            '  initial closed;\n'
            '  state closed { open => opened; }\n'
            '  state opened { entry { print("OPEN"); } close => closed; }\n'
            '}\n'
            'send(door, open);\n',
            'OPEN',
        ),
    ],
    'netl62019': [
        (
            'NODE Animal\n'
            'NODE Bird\n'
            'NODE Penguin\n'
            'NODE Tweety\n'
            'ISA Bird Animal\n'
            'ISA Penguin Bird\n'
            'ISA Tweety Penguin\n'
            'REL Bird canFly yes\n'
            'REL Penguin canFly no\n'
            'CANCEL Penguin Bird\n'
            'QUERY Tweety canFly\n'
            'PRINT "|"\n'
            'NODE Canary\n'
            'ISA Canary Bird\n'
            'QUERY Canary canFly\n',
            'no|yes',
        ),
        (
            'NODE Mammal\n'
            'NODE Marine\n'
            'NODE Whale\n'
            'NODE Dog\n'
            'NODE Dolphin\n'
            'ISA Whale Mammal\n'
            'ISA Whale Marine\n'
            'ISA Dog Mammal\n'
            'ISA Dolphin Marine\n'
            'PROPAGATE_DOWN Mammal M1\n'
            'PROPAGATE_DOWN Marine M2\n'
            'INTERSECT M1 M2\n',
            'Whale',
        ),
        (
            'NODE Red\n'
            'NODE Fruit\n'
            'NODE Apple\n'
            'ISA Apple Red\n'
            'ISA Apple Fruit\n'
            'PROPAGATE_UP Apple A\n'
            'MARK Red B\n'
            'INTERSECT A B\n',
            'Red',
        ),
    ],
    'patchwork62019': [
        (
            'MODULE scale_and_translate\n'
            '  INPUTS: in_x, factor, offset\n'
            '  OUTPUTS: out_x\n'
            '  NODE add_x = Add(0, offset)\n'
            '  NODE mult_x = Multiply(in_x, factor)\n'
            '  CONNECT mult_x.result -> add_x.a\n'
            '  BIND out_x = add_x.result\n'
            'END_MODULE\n'
            'RUN scale_and_translate(6, 5, 12)\n',
            '42',
        ),
        (
            'MODULE clamp_sum\n'
            '  INPUTS: a, b\n'
            '  OUTPUTS: y\n'
            '  NODE s = Add(a, b)\n'
            '  NODE c = Clamp(0, 0, 100)\n'
            '  CONNECT s.result -> c.a\n'
            '  BIND y = c.result\n'
            'END_MODULE\n'
            'RUN clamp_sum(80, 50)\n',
            '100',
        ),
        (
            'MODULE pipe\n'
            '  INPUTS: x\n'
            '  OUTPUTS: z\n'
            '  NODE dbl = Scale(x, 2)\n'
            '  NODE inc = Add(0, 3)\n'
            '  CONNECT dbl.result -> inc.a\n'
            '  BIND z = inc.result\n'
            'END_MODULE\n'
            'RUN pipe(10)\n',
            '23',
        ),
    ],
}

bad = {
    'lm362019': [
        'INTERFACE T; VAR a: INTEGER := 1; PROCEDURE P(x: INTEGER); REQUIRES x > 0; MODIFIES NOTHING; END T.\nMODULE T; PROCEDURE P(x: INTEGER) = BEGIN a := 2; END P; BEGIN P(1); END T.',
        'INTERFACE T; PROCEDURE P(x: INTEGER); REQUIRES x > 0; END T.\nMODULE T; PROCEDURE P(x: INTEGER) = BEGIN END P; BEGIN P(0); END T.',
    ],
    'lucy62019': ['machine m { initial nope; state a {} }', 'send(missing, ev);'],
    'netl62019': ['QUERY missing_node rel', 'BOGUS_CMD 1'],
    'patchwork62019': [
        'MODULE cyc\nINPUTS: x\nOUTPUTS: y\nNODE a = Add(0, 1)\nNODE b = Add(0, 1)\nCONNECT a.result -> b.a\nCONNECT b.result -> a.a\nBIND y = b.result\nEND_MODULE\nRUN cyc(1)\n',
        'RUN missing(1)\n',
    ],
}

refs = {
    'lm362019': 'en.wikipedia.org/wiki/Larch_family',
    'lucy62019': 'matthewphillips.info/programming/lucy',
    'netl62019': 'en.wikipedia.org/wiki/NETL',
    'patchwork62019': 'hopl.info/showlanguage.prx?exp=6437',
}

wrap = {
    'lm362019': emit_lm3,
    'lucy62019': emit_lucy,
    'netl62019': emit_netl,
    'patchwork62019': emit_patchwork,
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp62019b_{k}.js'], tests[k], refs[k])
