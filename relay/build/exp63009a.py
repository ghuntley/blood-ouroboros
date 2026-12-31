D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_sdl92(raw):
    left, right = raw.split(D)
    parts = ['PROCESS Emit;\nSTART;\n']
    for c in _chunk(left):
        parts.append('  WRITE("' + _esc_dq(c) + '");\n')
    parts.append('  WRITE("' + D + '");\n')
    for c in _chunk(right):
        parts.append('  WRITE("' + _esc_dq(c) + '");\n')
    parts.append('  STOP;\nENDPROCESS Emit;\n')
    return _make_source(raw, ''.join(parts), 'sdl9263009')


def emit_shortcode(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('59 "' + _esc_dq(c) + '"\n')
    parts.append('59 "' + D + '"\n')
    for c in _chunk(right):
        parts.append('59 "' + _esc_dq(c) + '"\n')
    parts.append('08\n')
    return _make_source(raw, ''.join(parts), 'shortcode63009')


def emit_supernova(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('write "' + _esc_dq(c) + '"\n')
    parts.append('write "' + D + '"\n')
    for c in _chunk(right):
        parts.append('write "' + _esc_dq(c) + '"\n')
    return _make_source(raw, ''.join(parts), 'supernova63009')


def emit_tcsp(raw):
    left, right = raw.split(D)
    stmts = ['EMIT "' + _esc_dq(c) + '"' for c in _chunk(left)]
    stmts.append('EMIT "' + D + '"')
    stmts.extend('EMIT "' + _esc_dq(c) + '"' for c in _chunk(right))
    return _make_source(raw, 'RUN (\n  ' + ' ;\n  '.join(stmts) + '\n);\n', 'tcsp63009')


def emit_tl1(raw):
    left, right = raw.split(D)
    parts = []
    tag = 1
    for c in _chunk(left):
        parts.append(f'OUT-TEXT:NE::{tag}:"' + _esc_dq(c) + '";\n')
        tag += 1
    parts.append(f'OUT-TEXT:NE::{tag}:"' + D + '";\n')
    tag += 1
    for c in _chunk(right):
        parts.append(f'OUT-TEXT:NE::{tag}:"' + _esc_dq(c) + '";\n')
        tag += 1
    return _make_source(raw, ''.join(parts), 'tl163009')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'sdl9263009': emit_sdl92,
    'shortcode63009': emit_shortcode,
    'supernova63009': emit_supernova,
    'tcsp63009': emit_tcsp,
    'tl163009': emit_tl1,
}


SPECS = {
    'sdl9263009': (
        'SDL 92',
        'ITU-T Z.100 SDL-92 EFSM protocol language (SYSTEM, PROCESS, STATE/INPUT/OUTPUT, DECISION) / CPython WASI',
        'https://en.wikipedia.org/wiki/Specification_and_Description_Language',
        [
            (
                'SYSTEM Vending;\n'
                'SIGNAL Coin(INTEGER), Dispense(INTEGER);\n'
                'PROCESS Machine;\n'
                '  DCL total INTEGER := 0;\n'
                '  DCL v INTEGER;\n'
                '  START;\n'
                '    OUTPUT Coin(15) TO Machine;\n'
                '    OUTPUT Coin(27) TO Machine;\n'
                '    NEXTSTATE Idle;\n'
                '  STATE Idle;\n'
                '    INPUT Coin(v);\n'
                '      TASK total := total + v;\n'
                '      DECISION total >= 40;\n'
                '        (TRUE): WRITELN("DISPENSE:", total); STOP;\n'
                '        ELSE: NEXTSTATE Idle;\n'
                '      ENDDECISION;\n'
                '  ENDSTATE Idle;\n'
                'ENDPROCESS Machine;\n'
                'ENDSYSTEM Vending;\n',
                'DISPENSE:42\n',
            ),
            (
                'SYSTEM PingPong;\n'
                'PROCESS Sender;\n'
                '  START;\n'
                '    OUTPUT Ping(7) TO Receiver;\n'
                '    STOP;\n'
                'ENDPROCESS Sender;\n'
                'PROCESS Receiver;\n'
                '  DCL x INTEGER;\n'
                '  START;\n'
                '    NEXTSTATE Wait;\n'
                '  STATE Wait;\n'
                '    INPUT Ping(x);\n'
                '      WRITELN("PONG=", x * 2);\n'
                '      STOP;\n'
                '  ENDSTATE Wait;\n'
                'ENDPROCESS Receiver;\n'
                'ENDSYSTEM PingPong;\n',
                'PONG=14\n',
            ),
            (
                'PROCESS Wild;\n'
                '  DCL n INTEGER;\n'
                '  START;\n'
                '    OUTPUT Tick(99) TO Wild;\n'
                '    NEXTSTATE Ready;\n'
                '  STATE *;\n'
                '    INPUT Tick(n);\n'
                '      WRITELN(n);\n'
                '      STOP;\n'
                'ENDPROCESS Wild;\n',
                '99\n',
            ),
            (
                'PROCESS Simple;\n'
                '  START;\n'
                '    WRITE("SDL-92");\n'
                '    WRITELN("!");\n'
                '    STOP;\n'
                'ENDPROCESS Simple;\n',
                'SDL-92!\n',
            ),
        ],
        [
            'PROCESS Bad; START; OUTPUT X TO Ghost; STOP; ENDPROCESS;',
            'SYSTEM Empty; ENDSYSTEM;',
        ],
    ),
    'shortcode63009': (
        'Short Code or SHORTCODE',
        '1949/1950 Mauchly & Schmitt UNIVAC/BINAC Short Code 2-char opcode interpreter (00..59, 12-byte word pairs) / CPython WASI',
        'https://en.wikipedia.org/wiki/Short_Code_(computer_language)',
        [
            (
                '# Packed 12-char UNIVAC words: X1=8, Y1=4, X3=(X1+Y1)/Y1\n'
                '00X103@80000\n'
                '00Y103@40000\n'
                '00X30309X107\n'
                'Y10204Y10000\n'
                '58 X3\n'
                '08\n',
                '3\n',
            ),
            (
                '# Square (10) and square root (20) + ABS (06)\n'
                'X1 03 01 @5\n'
                'X2 03 06 X1\n'
                'X3 03 X2 10\n'
                'X4 03 X3 20\n'
                '58 X4\n'
                '08\n',
                '5\n',
            ),
            (
                '# Conditional branch loop: sum 1..5 using 41 (==0) and 42 (jump)\n'
                'X1 03 @5\n'
                'X2 03 @0\n'
                'L1 X2 03 X2 07 X1\n'
                'X1 03 X1 01 @1\n'
                '41 X1 L2\n'
                '42 L1\n'
                'L2 58 X2\n'
                '08\n',
                '15\n',
            ),
            (
                '59 "SHORTCODE"\n'
                '59 @10\n'
                '08\n',
                'SHORTCODE\n',
            ),
        ],
        [
            'X1 03 @1 04 @0\n',
            'X1 03 Z9\n',
        ],
    ),
    'supernova63009': (
        'Supernova',
        'Mahmoud Fayed PWFD natural-language scripting (descriptive clauses, filler elision, window/console) / CPython WASI',
        'https://rosettacode.org/wiki/Category:Supernova',
        [
            (
                'I want window and the window title is "Hello, Supernova".\n',
                'window.title=Hello, Supernova\n',
            ),
            (
                'the total is 0.\n'
                'step is 1.\n'
                'repeat 5 times\n'
                '  total is total plus step.\n'
                '  step is step plus 1.\n'
                'end\n'
                'say total.\n',
                '15\n',
            ),
            (
                'x is 6 times 7.\n'
                'if x exceeds 40 then\n'
                '  print "BIG"\n'
                'else\n'
                '  print "SMALL"\n'
                'end\n',
                'BIG\n',
            ),
            (
                'write "PWFD-OK\\n".\n',
                'PWFD-OK\n',
            ),
        ],
        [
            'repeat 3 times\n  say "unclosed"\n',
            'say unknown_identifier.\n',
        ],
    ),
    'tcsp63009': (
        'TCSP',
        'Reed-Roscoe-Davies-Hoare Timed CSP process algebra (WAIT, |>, /\\, [| sync |], ->) / CPython WASI',
        'https://pldb.io/concepts/tcsp.html',
        [
            (
                '-- Timeout process: P tries Wait 5 then tick, times out at 3 to fallback\n'
                'P = WAIT 5 -> tick -> SKIP;\n'
                'Q = alarm -> WAIT 2 -> done -> SKIP;\n'
                'RUN (P |> 3 Q);\n',
                'alarm@3 -> done@5 -> SKIP@5\n',
            ),
            (
                '-- Parallel synchronization on shared event sync\n'
                'A = a -> WAIT 2 -> sync -> SKIP;\n'
                'B = WAIT 4 -> b -> sync -> SKIP;\n'
                'RUN (A [| sync |] B);\n',
                'a@0 -> b@4 -> sync@4 -> SKIP@4\n',
            ),
            (
                '-- Timed interrupt\n'
                'Fast = ping -> WAIT 10 -> pong -> SKIP;\n'
                'Handler = timeout -> SKIP;\n'
                'RUN (Fast /\\ 4 Handler);\n',
                'ping@0 -> timeout@4 -> SKIP@4\n',
            ),
            (
                'RUN (EMIT "TCSP-OK\\n");\n',
                'TCSP-OK\n',
            ),
        ],
        [
            'RUN MissingProc;',
            'P = a ->',
        ],
    ),
    'tl163009': (
        'TL1',
        'Bellcore/Telcordia GR-831-CORE Transaction Language 1 (VERB-MOD:TID:AID:CTAG:PAYLOAD;) / CPython WASI',
        'https://en.wikipedia.org/wiki/Transaction_Language_1',
        [
            (
                'ACT-USER:NODE1:ADMIN:100::SECRET;\n'
                'ENT-EQPT:NODE1:OC3-1-1:101::TYPE=OPTIC,STATE=IS;\n'
                'RTRV-EQPT:NODE1:ALL:102;\n',
                'M 100 COMPLD NODE1 USER=ADMIN\n'
                'M 101 COMPLD NODE1 OC3-1-1\n'
                'M 102 COMPLD NODE1 OC3-1-1:STATE=IS,TYPE=OPTIC\n',
            ),
            (
                'ED-SYS:SITE_A::201:::TMG=EXT1544,AAT=5;\n'
                'RTRV-SYS:SITE_A::202;\n',
                'M 201 COMPLD SITE_A\n'
                'M 202 COMPLD SITE_A AAT=5,TID=LOCAL_NE,TMG=EXT1544\n',
            ),
            (
                'ENT-EQPT:N1:SLOT1:1::RATE=10G;\n'
                'ED-EQPT:N1:SLOT1:2::RATE=40G;\n'
                'RTRV-EQPT:N1:SLOT1:3;\n'
                'DLT-EQPT:N1:SLOT1:4;\n',
                'M 1 COMPLD N1 SLOT1\n'
                'M 2 COMPLD N1 SLOT1\n'
                'M 3 COMPLD N1 SLOT1:RATE=40G\n'
                'M 4 COMPLD N1 SLOT1\n',
            ),
            (
                'OUT-TEXT:N1::9:"TL1-RAW\\n";\n',
                'TL1-RAW\n',
            ),
        ],
        [
            'RTRV-EQPT:N1:MISSING:1;',
            'BAD-CMD:N1::;',
        ],
    ),
}

labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
bad = {k: v[4] for k, v in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp63009a.py', k], tests, ref)
