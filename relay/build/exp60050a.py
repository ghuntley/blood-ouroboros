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


def emit_ninepac(raw):
    left, right = raw.split(D)
    parts = ['$JOB 9PAC_EMIT\n$EXECUTE 9PAC\nREPORT\n']
    for ch in _chunk(left):
        parts.append('LINE TYPE=DETAIL, TEXT="' + _esc_dq(ch) + '", NL=NO\n')
    parts.append('LINE TYPE=DETAIL, TEXT="' + D + '", NL=NO\n')
    for ch in _chunk(right):
        parts.append('LINE TYPE=DETAIL, TEXT="' + _esc_dq(ch) + '", NL=NO\n')
    return _make_source(raw, ''.join(parts), 'ninepac60050')


def emit_alonzo(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append('"' + _esc_dq(ch) + '"')
    items.append('"' + D + '"')
    for ch in _chunk(right):
        items.append('"' + _esc_dq(ch) + '"')
    return _make_source(raw, 'concat([\n' + ',\n'.join(items) + '\n])\n', 'alonzo60050')


def emit_argos(raw):
    left, right = raw.split(D)
    acts = []
    for ch in _chunk(left):
        acts.append('write("' + _esc_dq(ch) + '")')
    acts.append('write("' + D + '")')
    for ch in _chunk(right):
        acts.append('write("' + _esc_dq(ch) + '")')
    prog = (
        '// @steps tick\n'
        'main Emit(tick)()\n'
        'process Emit(tick)() {\n'
        '  controller {\n'
        '    init s0\n'
        '    s0 {} -> s1 with tick / ' + ', '.join(acts) + ';\n'
        '    s1 {}\n'
        '  }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'argos60050')


def emit_avalon(raw):
    left, right = raw.split(D)
    parts = ['int main() {\n  TRANSACTION {\n']
    for ch in _chunk(left):
        parts.append('    printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('    printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('    printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('    COMMIT;\n  }\n  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'avalon60050')


def emit_bitc(raw):
    left, right = raw.split(D)
    parts = ['(define (main) : void\n  (begin\n']
    for ch in _chunk(left):
        parts.append('    (write "' + _esc_dq(ch) + '")\n')
    parts.append('    (write "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('    (write "' + _esc_dq(ch) + '")\n')
    parts.append('  ))\n')
    return _make_source(raw, ''.join(parts), 'bitc60050')


def emit_carpet(raw):
    left, right = raw.split(D)
    parts = [
        'cadef {\n'
        '  dimension 1;\n'
        '  radius 1;\n'
        '  grid 1;\n'
        '  steps 1;\n'
        '  state (int v);\n'
        '  neighbor Self[1] ([0] C);\n'
        '}\n'
        '{\n'
        '  if (step == 0) {\n'
    ]
    for ch in _chunk(left):
        parts.append('    printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('    printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('    printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'carpet60050')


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
    'ninepac60050': emit_ninepac,
    'alonzo60050': emit_alonzo,
    'argos60050': emit_argos,
    'avalon60050': emit_avalon,
    'bitc60050': emit_bitc,
    'carpet60050': emit_carpet,
}

SPECS = {
    'ninepac60050': (
        '9PAC',
        'SHARE 7090 9PAC file processor (FILE/MATCH/UPDATE) and report generator (CONTROL BREAK/LINE/TOTAL) / CPython WASI',
        'en.wikipedia.org/wiki/IBM_709/90_9PAC',
        [
            (
                '$JOB INV9PAC\n'
                '$EXECUTE 9PAC\n'
                'FILE MSTRIN, INPUT, FIXED, 24, 240\n'
                'FILE TRANS, INPUT, FIXED, 24, 240\n'
                'FILE MSTROUT, OUTPUT, FIXED, 24, 240\n'
                'DATA MSTRIN\n'
                'A100  WIDGET     010\n'
                'B200  GADGET     025\n'
                'END DATA\n'
                'DATA TRANS\n'
                'B200  GADGET     040\n'
                'C300  BOLT       015\n'
                'END DATA\n'
                'MATCH MSTRIN(1-4), TRANS(1-4)\n'
                'UPDATE MSTRIN, TRANS, MSTROUT\n'
                'REPORT TITLE="STOCK REPORT", FILE=MSTROUT\n'
                'LINE TYPE=HEADING, TEXT="ID   ITEM   QTY"\n'
                'LINE TYPE=DETAIL, DATA=(MSTROUT.1-4, MSTROUT.7-14, MSTROUT.18-20)\n'
                'TOTAL TYPE=FINAL, TEXT="TOTAL:", SUM=(MSTROUT.18-20)\n',
                'STOCK REPORT\n'
                'ID   ITEM   QTY\n'
                'A100 WIDGET 010\n'
                'B200 GADGET 040\n'
                'C300 BOLT 015\n'
                'TOTAL: 65\n',
            ),
            (
                'FILE SALES, INPUT, FIXED, 16, 160\n'
                'DATA SALES\n'
                'N1   12\n'
                'N1   08\n'
                'S2   30\n'
                'END DATA\n'
                'REPORT FILE=SALES\n'
                'CONTROL BREAK(SALES.1-2)\n'
                'LINE TYPE=DETAIL, DATA=(SALES.1-2, SALES.6-7)\n'
                'TOTAL TYPE=SUBTOTAL, TEXT="SUB:", SUM=(SALES.6-7)\n'
                'TOTAL TYPE=FINAL, TEXT="ALL:", SUM=(SALES.6-7)\n',
                'N1 12\n'
                'N1 08\n'
                'SUB: 20\n'
                'S2 30\n'
                'SUB: 30\n'
                'ALL: 50\n',
            ),
            (
                'FILE LOGS, INPUT, FIXED, 10, 100\n'
                'DATA LOGS\n'
                'K1 004\n'
                'K2 005\n'
                'END DATA\n'
                'REPORT\n'
                'LINE TYPE=HEADING, TEXT="HEADER"\n'
                'LINE TYPE=DETAIL, DATA=(LOGS.1-2, LOGS.4-6)\n'
                'TOTAL TYPE=FINAL, SUM=(LOGS.4-6)\n',
                'HEADER\n'
                'K1 004\n'
                'K2 005\n'
                '9\n',
            ),
            (
                emit_ninepac('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'FILE IN1, INPUT, FIXED, 10, 100\nMATCH IN1(1-4), MISSING(1-4)\n',
    ),
    'alonzo60050': (
        'Alonzo',
        'Ramsdell non-strict functional stream language with lazy thunks, letrec mutual recursion and strict vectors / CPython WASI',
        'pldb.io/concepts/alonzo.html',
        [
            (
                'letrec\n'
                '  nats = \\n -> cons(n, nats(n + 1));\n'
                '  take = \\k xs -> if k == 0 then nil else cons(head(xs), take(k - 1, tail(xs)));\n'
                '  sum = \\xs -> if null(xs) then 0 else head(xs) + sum(tail(xs))\n'
                'in\n'
                '  sum(take(5, nats(10)))\n',
                '60',
            ),
            (
                'letrec\n'
                '  even = \\n -> if n == 0 then true else odd(n - 1);\n'
                '  odd = \\n -> if n == 0 then false else even(n - 1)\n'
                'in\n'
                '  let safe = \\b x y -> if b then x else y in\n'
                '    if even(12) then str(safe(true, 42, 1 / 0)) ++ "!" else "no"\n',
                '42!',
            ),
            (
                'let v = vec(10, 20, 30) in\n'
                'let s = \\i -> str(vref(v, i)) in\n'
                '  concat([s(0), ":", s(2), "/", str(vlen(v))])\n',
                '10:30/3',
            ),
            (
                emit_alonzo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'let x = 1 / 0 in x + 1\n',
    ),
    'argos60050': (
        'Argos',
        'Maraninchi synchronous reactive automata, internal instantaneous broadcast, parallel composition and refinement / CPython WASI',
        'pldb.io/concepts/argos.html',
        [
            (
                '// @steps ia; ia; ia;\n'
                'main simple(ia)(ib)\n'
                'process simple(ia)(ib) {\n'
                '  controller {\n'
                '    init zero\n'
                '    zero {} -> one with ia;\n'
                '    one {} -> zero with ia / ib;\n'
                '  }\n'
                '}\n',
                'step 2: ib\n',
            ),
            (
                '// @steps a; a;\n'
                'main dialogue(a)(o)\n'
                'process dialogue(a)(o) {\n'
                '  internal b {\n'
                '    controller {\n'
                '      init S0\n'
                '      S0 {} -> S1 with a / b;\n'
                '      S1 {} -> S0 with a;\n'
                '    }\n'
                '    ||\n'
                '    controller {\n'
                '      init R0\n'
                '      R0 {} -> R1 with b / o;\n'
                '      R1 {} -> R0 with a;\n'
                '    }\n'
                '  }\n'
                '}\n',
                'step 1: o\n',
            ),
            (
                '// @steps tick; tick; reset; tick;\n'
                'main machine(tick, reset)(out)\n'
                'process machine(tick, reset)(out) {\n'
                '  controller {\n'
                '    init Active\n'
                '    Active {\n'
                '      controller {\n'
                '        init A0\n'
                '        A0 {} -> A1 with tick;\n'
                '        A1 {} -> A0 with tick / out;\n'
                '      }\n'
                '    } -> Idle with reset;\n'
                '    Idle {} -> Active with tick;\n'
                '  }\n'
                '}\n',
                'step 2: out\n',
            ),
            (
                emit_argos('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        (
            '// @steps go\n'
            'main cyclic(go)(o)\n'
            'process cyclic(go)(o) {\n'
            '  internal x {\n'
            '    controller {\n'
            '      init s0\n'
            '      s0 {} -> s1 with go & !x / x, o;\n'
            '      s1 {}\n'
            '    }\n'
            '  }\n'
            '}\n'
        ),
    ),
    'avalon60050': (
        'Avalon/C++',
        'CMU Avalon/C++ recoverable/atomic objects, locks, pin/unpin and TRANSACTION COMMIT/ABORT rollback / CPython WASI',
        'hopl.info/showlanguage.prx?exp=1201',
        [
            (
                'class Account : public atomic {\n'
                'public:\n'
                '  int balance = 100;\n'
                '  void deposit(int amt) {\n'
                '    write_lock();\n'
                '    pin();\n'
                '    balance += amt;\n'
                '    unpin();\n'
                '  }\n'
                '  int get() {\n'
                '    read_lock();\n'
                '    return balance;\n'
                '  }\n'
                '};\n'
                'int main() {\n'
                '  Account a;\n'
                '  TRANSACTION {\n'
                '    a.deposit(50);\n'
                '    COMMIT;\n'
                '  }\n'
                '  TRANSACTION {\n'
                '    a.deposit(999);\n'
                '    ABORT;\n'
                '  }\n'
                '  printf("bal=%d\\n", a.get());\n'
                '  return 0;\n'
                '}\n',
                'bal=150\n',
            ),
            (
                'class Box : public recoverable {\n'
                'public:\n'
                '  int v = 10;\n'
                '  void setv(int x) { pin(); v = x; unpin(); }\n'
                '};\n'
                'int main() {\n'
                '  Box b;\n'
                '  TRANSACTION {\n'
                '    b.setv(20);\n'
                '    TRANSACTION {\n'
                '      b.setv(99);\n'
                '      ABORT;\n'
                '    }\n'
                '    b.setv(b.v + 5);\n'
                '  }\n'
                '  cout << b.v << endl;\n'
                '  return 0;\n'
                '}\n',
                '25\n',
            ),
            (
                'int fact(int n) {\n'
                '  int r = 1;\n'
                '  for (int i = 2; i <= n; i++) {\n'
                '    r = r * i;\n'
                '  }\n'
                '  return r;\n'
                '}\n'
                'int main() {\n'
                '  cout << "5!=" << fact(5) << endl;\n'
                '  return 0;\n'
                '}\n',
                '5!=120\n',
            ),
            (
                emit_avalon('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'int main() { ABORT; return 0; }\n',
    ),
    'bitc60050': (
        'BitC',
        'Shapiro BitC S-expression systems language with static types, immutability, mutable structs, bitfields and byref / CPython WASI',
        'en.wikipedia.org/wiki/BitC',
        [
            (
                '(defstruct (StatusReg : mutable)\n'
                '  (enabled : bool : offset 0 : width 1)\n'
                '  (mode : uint8 : offset 1 : width 3))\n'
                '(define (bump (p : (byref int32))) : void\n'
                '  (set! p (+ p 5)))\n'
                '(define (main) : void\n'
                '  (let ((x : (mutable int32) 10)\n'
                '        (r : StatusReg (StatusReg true 11)))\n'
                '    (bump x)\n'
                '    (println "x=" x " mode=" r.mode)))\n',
                'x=15 mode=3\n',
            ),
            (
                '(define (fib (n : int32)) : int32\n'
                '  (cond\n'
                '    ((<= n 1) n)\n'
                '    (else (+ (fib (- n 1)) (fib (- n 2))))))\n'
                '(define (main) : void\n'
                '  (println (fib 7)))\n',
                '13\n',
            ),
            (
                '(def base : int32 6)\n'
                '(define (main) : void\n'
                '  (let ((y : int32 7))\n'
                '    (if (> (* base y) 40)\n'
                '      (print "ok=" (* base y))\n'
                '      (print "no"))))\n',
                'ok=42',
            ),
            (
                emit_bitc('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(def x : int32 10)\n(define (main) : void (set! x 20))\n',
    ),
    'carpet60050': (
        'Carpet',
        'Spezzano & Talia CARPET cellular automata C-extension with cadef, neighborhood templates and synchronous update() / CPython WASI',
        'pldb.io/concepts/carpet.html',
        [
            (
                'cadef {\n'
                '  dimension 1;\n'
                '  radius 1;\n'
                '  grid 5;\n'
                '  steps 3;\n'
                '  state (int alive);\n'
                '  neighbor LR[2] ([-1] Left, [1] Right);\n'
                '}\n'
                '{\n'
                '  if (step == 0) {\n'
                '    if (cell_x == 2) update(cell alive, 1);\n'
                '  } else if (step == 1) {\n'
                '    update(cell alive, cell alive + Left alive + Right alive);\n'
                '  } else {\n'
                '    printf("%d", cell alive);\n'
                '  }\n'
                '}\n',
                '01110',
            ),
            (
                'cadef {\n'
                '  dimension 2;\n'
                '  radius 1;\n'
                '  grid 3, 3;\n'
                '  steps 3;\n'
                '  state (short val);\n'
                '  neighbor VonN[4] ([0,-1] N, [-1,0] W, [0,1] S, [1,0] E);\n'
                '}\n'
                '{\n'
                '  if (step == 0) {\n'
                '    if (cell_x == 1 && cell_y == 1) update(cell val, 10);\n'
                '  } else if (step == 1) {\n'
                '    update(cell val, N val + W val + S val + E val + cell val);\n'
                '  } else if (cell_x == 1 && cell_y == 0) {\n'
                '    printf("top=%d\\n", cell val);\n'
                '  }\n'
                '}\n',
                'top=10\n',
            ),
            (
                'cadef {\n'
                '  dimension 1;\n'
                '  radius 1;\n'
                '  grid 1;\n'
                '  steps 1;\n'
                '  state (int x);\n'
                '  neighbor N[1] ([0] C);\n'
                '}\n'
                'int acc = 0;\n'
                '{\n'
                '  for (int i = 1; i <= 4; i++) acc += i;\n'
                '  printf("sum=%d\\n", acc);\n'
                '}\n',
                'sum=10\n',
            ),
            (
                emit_carpet('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        (
            'cadef {\n'
            '  dimension 2;\n'
            '  radius 1;\n'
            '  state (int v);\n'
            '  neighbor Bad[1] ([2,0] TooFar);\n'
            '}\n'
            '{ update(cell v, 1); }\n'
        ),
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60050a.py', k], tests, ref)
