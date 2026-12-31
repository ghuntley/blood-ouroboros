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


def emit_bla(raw):
    left, right = raw.split(D)
    parts = ['main() do\n']
    for ch in _chunk(left):
        parts.append('  writes("' + _esc_dq(ch) + '")\n')
    parts.append('  writes("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  writes("' + _esc_dq(ch) + '")\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'bla60051')


def emit_albatross(raw):
    left, right = raw.split(D)
    parts = ['main do\n']
    for ch in _chunk(left):
        parts.append('  put("' + _esc_dq(ch) + '")\n')
    parts.append('  put("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  put("' + _esc_dq(ch) + '")\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'albatross60051')


def _adlib_emit_chunk(s):
    if not s:
        return ''
    args = []
    buf = []

    def flush():
        if buf:
            args.append("'" + ''.join(buf).replace("'", "''") + "'")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            args.append(f'chr({o})')
        else:
            buf.append(ch)
    flush()
    return '  write(' + ', '.join(args) + ');\n'


def emit_adlib(raw):
    left, right = raw.split(D)
    parts = ['comptype Emit;\nbegin\n']
    for ch in _chunk(left):
        parts.append(_adlib_emit_chunk(ch))
    parts.append("  write('" + D + "');\n")
    for ch in _chunk(right):
        parts.append(_adlib_emit_chunk(ch))
    parts.append('end;\n')
    return _make_source(raw, ''.join(parts), 'adlib60051')


def emit_acore(raw):
    left, right = raw.split(D)
    parts = ['(begin\n']
    for ch in _chunk(left):
        parts.append('  (display "' + _esc_dq(ch) + '")\n')
    parts.append('  (display "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (display "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'acore60051')


def emit_aum(raw):
    left, right = raw.split(D)
    parts = ['behave main() {\n']
    for ch in _chunk(left):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'aum60051')


def emit_soap(raw):
    left, right = raw.split(D)
    parts = ['       JOB EMIT\n       ENT START\nSTART  ']
    first = True
    for ch in _chunk(left):
        if first:
            parts.append('TYW "' + _esc_dq(ch) + '"\n')
            first = False
        else:
            parts.append('       TYW "' + _esc_dq(ch) + '"\n')
    if first:
        parts.append('TYW "' + D + '"\n')
        first = False
    else:
        parts.append('       TYW "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('       TYW "' + _esc_dq(ch) + '"\n')
    parts.append('       HLT 00\n       END START\n')
    return _make_source(raw, ''.join(parts), 'soap60051')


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
    'bla60051': emit_bla,
    'albatross60051': emit_albatross,
    'adlib60051': emit_adlib,
    'acore60051': emit_acore,
    'aum60051': emit_aum,
    'soap60051': emit_soap,
}

SPECS = {
    'bla60051': (
        'Bla',
        'Functional + first-class environments (self where), equational pattern matching, lambda and := / CPython WASI',
        'https://pldb.io/concepts/bla.html',
        [
            (
                'qsort([], _) = []\n'
                'qsort([h|t], lt) = append(qsort(filter(lambda(x) = lt(x, h), t), lt), [h | qsort(filter(lambda(x) = not lt(x, h), t), lt)])\n'
                'main() do\n'
                '  writeln(qsort([5, 2, 8, 1, 4], lambda(a, b) = a < b))\n'
                'end\n',
                '[1, 2, 4, 5, 8]\n',
            ),
            (
                'stack[T]() = self where\n'
                '  d = []\n'
                '  isempty() = d = []\n'
                '  push(x:T) do d := [x|d] end\n'
                '  pop():T = d | [] -> nil\n'
                '              | [h|t] -> h do d := t\n'
                'main() do\n'
                '  s = stack[int]()\n'
                '  s.push(10)\n'
                '  s.push(20)\n'
                '  writeln(s.pop(), ":", s.pop(), ":", s.isempty())\n'
                'end\n',
                '20:10:true\n',
            ),
            (
                'fib(0) = 0\n'
                'fib(1) = 1\n'
                'fib(n) = fib(n - 1) + fib(n - 2)\n'
                'main() do\n'
                '  writeln(map(fib, [1, 2, 3, 4, 5, 6]))\n'
                'end\n',
                '[1, 1, 2, 3, 5, 8]\n',
            ),
            (
                emit_bla('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'f(1) = 10\nmain() do writeln(f(2)) end\n',
    ),
    'albatross60051': (
        'albatross',
        'Static-verification language with algebraic classes, require/ensure contracts, inspect/case and all() proofs / CPython WASI',
        'https://pldb.io/concepts/albatross.html',
        [
            (
                'use alba.base.boolean end\n'
                'A: ANY class LIST[A] create [] (^) (head:A, tail:LIST[A]) end\n'
                'head(l:LIST[A]): A require l as _ ^ _ ensure -> inspect l case h ^ _ then h end\n'
                'len(l:LIST[A]): NAT ensure Result >= 0 is inspect l case [] then 0 case _ ^ t then 1 + len(t) end\n'
                'main do\n'
                '  put_line(head(10 ^ 20 ^ []), ":", len(10 ^ 20 ^ []))\n'
                'end\n',
                '10:2\n',
            ),
            (
                'use alba.base.boolean end\n'
                'all (a:BOOLEAN) require a ensure a end\n'
                'clamp_pos(x:INT): INT require x >= 0 ensure Result >= 0 is if x > 10 then 10 else x end\n'
                'main do\n'
                '  put_line(clamp_pos(4), ",", clamp_pos(25))\n'
                'end\n',
                '4,10\n',
            ),
            (
                'fact(n:NAT): NAT require n >= 0 ensure Result >= 1 is\n'
                '  if n = 0 then 1 else n * fact(n - 1) end\n'
                'main do\n'
                '  put_line(fact(5))\n'
                'end\n',
                '120\n',
            ),
            (
                emit_albatross('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'pos(x:INT): INT require x > 0 ensure Result > 0 is x\nmain do put_line(pos(0)) end\n',
    ),
    'adlib60051': (
        'ADLIB',
        'Stanford SABLE/ADLIB Pascal-based discrete-event HDL with comptype, inward/outward nets, assign delay and waitfor / CPython WASI',
        'https://pldb.io/concepts/adlib.html',
        [
            (
                'comptype Inverter(inward a: bit; outward y: bit);\n'
                'begin\n'
                '  while true do\n'
                '  begin\n'
                '    waitfor change(a);\n'
                '    if a = high then assign y := low delay 2\n'
                '    else assign y := high delay 2;\n'
                '  end;\n'
                'end;\n'
                'comptype Driver(outward sig: bit; inward obs: bit);\n'
                'begin\n'
                '  assign sig := high delay 1;\n'
                '  waitfor 5;\n'
                "  writeln('obs=', obs);\n"
                '  assign sig := low delay 1;\n'
                '  waitfor 5;\n'
                "  writeln('obs2=', obs);\n"
                'end;\n'
                'network\n'
                '  net w1, w2: bit;\n'
                '  u_inv: Inverter(w1, w2);\n'
                '  u_drv: Driver(w1, w2);\n'
                'end;\n',
                'obs=0\nobs2=1\n',
            ),
            (
                'comptype Counter;\n'
                'var i, acc: integer;\n'
                'begin\n'
                '  acc := 0;\n'
                '  for i := 1 to 5 do\n'
                '    acc := acc + i * i;\n'
                "  writeln('SUMSQ=', acc);\n"
                'end;\n',
                'SUMSQ=55\n',
            ),
            (
                'comptype Latch(inward d, clk: bit; outward q: bit);\n'
                'begin\n'
                '  waitfor change(clk);\n'
                '  if clk = high then assign q := d delay 1;\n'
                'end;\n'
                'comptype Bench(outward d, clk: bit; inward q: bit);\n'
                'begin\n'
                '  assign d := 42 delay 0;\n'
                '  assign clk := high delay 2;\n'
                '  waitfor 4;\n'
                "  writeln('Q=', q);\n"
                'end;\n'
                'network\n'
                '  net d, clk, q: bit;\n'
                '  ff: Latch(d, clk, q);\n'
                '  tb: Bench(d, clk, q);\n'
                'end;\n',
                'Q=42\n',
            ),
            (
                emit_adlib("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'comptype Bad; begin write(undefined_var); end;\n',
    ),
    'acore60051': (
        'Acore',
        'MIT Lisp-syntax core Actor language with define-actor, create, send, ask customer continuations and become / CPython WASI',
        'https://pldb.io/concepts/acore.html',
        [
            (
                '(define-actor Counter (init)\n'
                '  (state (count init))\n'
                '  (on (inc n)\n'
                '    (become (+ count n)))\n'
                '  (on (get)\n'
                '    (reply count)))\n'
                '(let ((c (create Counter 10)))\n'
                '  (send c \'inc 5)\n'
                '  (send c \'inc 27)\n'
                '  (display (ask c \'get))\n'
                '  (newline))\n',
                '42\n',
            ),
            (
                '(define-actor Printer ()\n'
                '  (on (say msg)\n'
                '    (display msg)\n'
                '    (newline)))\n'
                '(define-actor Relay (next)\n'
                '  (on (forward x)\n'
                '    (send next \'say (* x 3))))\n'
                '(let ((p (create Printer)))\n'
                '  (let ((r (create Relay p)))\n'
                '    (send r \'forward 7)\n'
                '    (send r \'forward 11)))\n',
                '21\n33\n',
            ),
            (
                '(define (fact n)\n'
                '  (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(define-actor Math ()\n'
                '  (on (fact n)\n'
                '    (reply (fact n))))\n'
                '(let ((m (create Math)))\n'
                '  (display (ask m \'fact 6))\n'
                '  (newline))\n',
                '720\n',
            ),
            (
                emit_acore('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(let ((x 1)) (send x \'ping))\n',
    ),
    'aum60051': (
        "A'UM",
        'ICOT stream-based concurrent OO language with class, !slot state, <- stream sends and merge() / CPython WASI',
        'https://dblp.org/rec/conf/oopsla/YoshidaC88.html',
        [
            (
                'class Accum(init) {\n'
                '  slot total = init;\n'
                '  method add(x) { !total = !total + x; }\n'
                '  method show() { writeln("TOTAL=", !total); }\n'
                '}\n'
                'behave main() {\n'
                '  a = new Accum(10);\n'
                '  b = new Accum(100);\n'
                '  m = merge(a, b);\n'
                '  m <- add(5);\n'
                '  a <- show();\n'
                '  b <- show();\n'
                '}\n',
                'TOTAL=15\nTOTAL=105\n',
            ),
            (
                'class Base(v) {\n'
                '  slot val = v;\n'
                '  method scale(k) { !val = !val * k; }\n'
                '}\n'
                'class Logger(v) : Base {\n'
                '  method log(tag) { writeln(tag, ":", !val); }\n'
                '}\n'
                'behave main() {\n'
                '  x = new Logger(7);\n'
                '  x <- scale(6);\n'
                '  x <- log("ANS");\n'
                '}\n',
                'ANS:42\n',
            ),
            (
                'class Buffer() {\n'
                '  slot items = [];\n'
                '  method put(x) { !items = append(!items, [x]); }\n'
                '  method dump() { writeln(!items); }\n'
                '}\n'
                'behave main() {\n'
                '  q = new Buffer();\n'
                '  q <- put(1);\n'
                '  q <- put(2);\n'
                '  q <- put(3);\n'
                '  q <- dump();\n'
                '}\n',
                '[1, 2, 3]\n',
            ),
            (
                emit_aum('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'class C() { method f() { writeln(!missing); } }\nbehave main() { o = new C(); o <- f(); }\n',
    ),
    'soap60051': (
        'CASE SOAP III',
        "Donald Knuth's 1958 Case Institute IBM 650 Symbolic Optimal Assembly Program & 10-digit decimal drum VM / CPython WASI",
        'https://en.wikipedia.org/wiki/Symbolic_Optimal_Assembly_Program',
        [
            (
                '       JOB ADDDEMO\n'
                '       ENT START\n'
                'START  RAL VAL1\n'
                '       ALO VAL2\n'
                '       STL RESULT\n'
                '       TYW HDR\n'
                '       PCH RESULT\n'
                '       HLT 00\n'
                'VAL1   BCD 1235\n'
                'VAL2   BCD 765\n'
                'RESULT BCD 0\n'
                'HDR    ALF "TOTAL="\n'
                '       END START\n',
                'TOTAL=2000\n',
            ),
            (
                '* Sum 1..5 on IBM 650\n'
                '       JOB SUM5\n'
                '       ENT INIT\n'
                'INIT   RAL ZERO\n'
                '       STL ACC\n'
                '       RAL FIVE\n'
                '       STL CNT\n'
                'LOOP   RAL ACC\n'
                '       ALO CNT\n'
                '       STL ACC\n'
                '       RAL CNT\n'
                '       SLO ONE\n'
                '       STL CNT\n'
                '       NZE LOOP\n'
                '       PCH ACC\n'
                '       HLT 00\n'
                'ZERO   BCD 0\n'
                'ONE    BCD 1\n'
                'FIVE   BCD 5\n'
                'CNT    BLR 1\n'
                'ACC    BLR 1\n'
                '       END INIT\n',
                '15\n',
            ),
            (
                '       JOB MPYDIV\n'
                '       ENT GO\n'
                'GO     RAU SIX\n'
                '       MPY SEVEN\n'
                '       STL PROD\n'
                '       PCH PROD\n'
                '       HLT 00\n'
                'SIX    BCD 6\n'
                'SEVEN  BCD 7\n'
                'PROD   BLR 1\n'
                '       END GO\n',
                '42\n',
            ),
            (
                emit_soap('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '       JOB BAD\n       ENT START\nSTART  RAL MISSING\n       HLT 00\n       END START\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60051a.py', k], tests, ref)
