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


def _esc_c(s):
    out = []
    for ch in s:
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
        elif ord(ch) < 32 or ord(ch) >= 127:
            out.append(f'\\x{ord(ch):02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _emit_c_str(raw, prefix, suffix, k, require_nl=False):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    body = raw
    if require_nl:
        if not raw.endswith('\n'):
            raise ValueError(f'{k} wrapper requires trailing LF')
        body = raw[:-1]
    left, right = body.split(D)
    text = f'{prefix}"{_esc_c(left)}{D}{_esc_c(right)}"{suffix}'
    return _make_source(raw, text, k)


def emit_lel(raw):
    return _emit_c_str(raw, '(print ', ')\n', 'lel81060', require_nl=False)


def emit_sigmaf(raw):
    return _emit_c_str(raw, 'printLn(', ')\n', 'sigmaf81060', require_nl=True)


def emit_score(raw):
    return _emit_c_str(raw, 'print ', '\n', 'score81060', require_nl=True)


def emit_nepalicode(raw):
    return _emit_c_str(raw, 'print(', ')\n', 'nepalicode81060', require_nl=True)


def emit_lighzy(raw):
    return _emit_c_str(raw, 'print(', ')\n', 'lighzy81060', require_nl=False)


def _spitbol_expr(s):
    if not s:
        return "''"
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == "'" or o < 32 or o >= 127:
            if buf:
                parts.append("'" + ''.join(buf) + "'")
                buf.clear()
            parts.append(f'char({o})')
        else:
            buf.append(ch)
    if buf:
        parts.append("'" + ''.join(buf) + "'")
    return ' '.join(parts)


def emit_setl4(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('setl4 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    segs = []
    if left:
        segs.append(_spitbol_expr(left))
    segs.append(f"'{D}'")
    if right:
        segs.append(_spitbol_expr(right))
    text = '        output = ' + ' '.join(segs) + '\n'
    return _make_source(raw, text, 'setl481060')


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
    'lel81060': emit_lel,
    'sigmaf81060': emit_sigmaf,
    'setl481060': emit_setl4,
    'score81060': emit_score,
    'nepalicode81060': emit_nepalicode,
    'lighzy81060': emit_lighzy,
}


_LEL_CLOSURE = (
    '; Lexical closures\n'
    '(function create-adder (adding-value)\n'
    '  (function new-adder (x)\n'
    '    (+ x adding-value)))\n'
    '(let add-five (create-adder 5))\n'
    '(let add-ten (create-adder 10))\n'
    '(print (add-five 10) "\\n")\n'
    '(print (add-ten 10) "\\n")\n'
)

_LEL_FACT = (
    '(function fact (n)\n'
    '  (if (<= n 1)\n'
    '    1\n'
    '    (* n (fact (- n 1)))))\n'
    '(print (apply fact (list 5)) "\\n")\n'
)

_LEL_LIST = (
    '(let xs (list 1 .. 5))\n'
    '(let ys (map xs (lambda (item idx) (* item (+ idx 1)))))\n'
    '(let sl (sublist ys 1 4))\n'
    '(print sl ":" (length sl) ":" (nth sl 2) "\\n")\n'
)

_SF_PRIME = (
    '-- Prime check\n'
    'let is_prime_number = fn x::int, i::int -> bool {\n'
    '    if x <= 1 then { => false; }\n'
    '    if x == i then { => true; }\n'
    '    if (x % i) == 0 then { => false; }\n'
    '    => is_prime_number(x, i + 1);\n'
    '}\n'
    'printLn(is_prime_number(11, 2))\n'
)

_SF_QSORT = (
    '/* QuickSort */\n'
    'let filter = fn c::function, l::list -> list {\n'
    '    if (l == []) then { => []; }\n'
    '    => if (c(l[0])) then {[l[0]]} else {[]} + filter(c, tail(l));\n'
    '}\n'
    'let qsort = fn l::list -> list {\n'
    '    if (l == []) then { => []; }\n'
    '    else {\n'
    '        let p = l[0];\n'
    '        let xs = tail(l);\n'
    '        let c_lesser = fn q::int -> bool { => (q < p) }\n'
    '        let c_greater = fn q::int -> bool { => (q >= p) }\n'
    '        => qsort(filter(c_lesser, xs)) + [p] + qsort(filter(c_greater, xs));\n'
    '    }\n'
    '}\n'
    'printLn(qsort([5, 1, 4, 2, 3]))\n'
)

_SF_TUPLE_SLICE = (
    'let value_list = [1, 2, 3, 4, 5, 6, 7, 8, 9]\n'
    'let t = (1, 2) + (3, 4)\n'
    'printLn(t)\n'
    'printLn(value_list[0, 8, 2])\n'
)

_S4_LOOP = (
    '* SETL4 iterator loop\n'
    "        it = new('iter 5 25 5')\n"
    '        total = 0\n'
    '        loop(it)\n'
    'next.it\n'
    '        v = next(it)                    :f(done.it)\n'
    '        total = total + v               :(next.it)\n'
    'done.it\n'
    '        output = total\n'
)

_S4_SETS = (
    "        ps = primes(12)\n"
    "        ev = filter(integers(10), 'even(=this)')\n"
    "        df = difference(ps, new('int 1 3'))\n"
    '        sorter(df, \'+k\')\n'
    '        output = show(df) \'|\' #ev \'|\' factorial(5)\n'
)

_S4_MAP = (
    "        m = new('map one:1 two:2')\n"
    "        put(m, 'three', 3)\n"
    "        stk = new('seq')\n"
    '        push(stk, 10)\n'
    '        push(stk, 20)\n'
    '        topv = pop(stk)\n'
    "        output = get(m, 'two') ':' get(m, 'three') ':' topv\n"
)

_SC_SUM = (
    '# Sum 1..10\n'
    'var a = 1\n'
    'var s = 0\n'
    'while a <= 10\n'
    '    set s = s + a\n'
    '    set a = a + 1\n'
    'end\n'
    'print s\n'
)

_SC_CTRL = (
    'var acc = 0\n'
    'var i = 0\n'
    'repeat 6 times\n'
    '    set i = i + 1\n'
    '    if i mod 2 == 0\n'
    '        continue\n'
    '    else if i > 5\n'
    '        break\n'
    '    else\n'
    '        set acc = acc + i * 2\n'
    '    end\n'
    'end\n'
    'print acc\n'
)

_SC_LOGIC = (
    'var name = "Chun"\n'
    'var ok = (true and not false) or false\n'
    'print "hello " + name + ":" + ok\n'
)

_NP_FIB = (
    '# Fibonacci\n'
    'kaam fib(n):\n'
    '    yedi n <= 1:\n'
    '        firta n\n'
    '    athawa n == 2:\n'
    '        firta 1\n'
    '    natra:\n'
    '        firta fib(n - 1) + fib(n - 2)\n'
    'print(fib(10))\n'
)

_NP_LOOP = (
    'total = 0\n'
    'ko_lagi i ma range(1, 7):\n'
    '    yedi i == 3:\n'
    '        agadi\n'
    '    yedi i == 6:\n'
    '        rok\n'
    '    total = total + i\n'
    'print(total)\n'
)

_NP_TRY = (
    'koshish:\n'
    '    x = 1 / 0\n'
    'samau err:\n'
    '    print("caught", sacho ra hoina jhut)\n'
    'antya:\n'
    '    print("done", khali)\n'
)

_LZ_SORT = (
    'let sort = fun(array) {\n'
    '    var i = 0\n'
    '    while (i < len(array) - 1) {\n'
    '        var j = i + 1\n'
    '        while (j < len(array)) {\n'
    '            if (array[i] > array[j]) {\n'
    '                array[i] += array[j]\n'
    '                array[j] = array[i] - array[j]\n'
    '                array[i] -= array[j]\n'
    '            }\n'
    '            ++j\n'
    '        }\n'
    '        ++i\n'
    '    }\n'
    '    return array\n'
    '}\n'
    'let nums = [32, 63, -12, 16, -21, 85, 12, 9, 11]\n'
    'println(sort(nums))\n'
)

_LZ_CLOSURE = (
    'let make_counter = fun(start) {\n'
    '    var n = start\n'
    '    return fun(delta) {\n'
    '        n += delta\n'
    '        return n\n'
    '    }\n'
    '}\n'
    'let c = make_counter(10)\n'
    'let a = c(2)\n'
    'let b = c(-1)\n'
    'println(a, ",", b)\n'
)

_LZ_CTRL = (
    'var x = 0\n'
    'var s = 0\n'
    'while (x < 10) {\n'
    '    ++x\n'
    '    if (x % 2 == 0) { continue }\n'
    '    else if (x > 7) { break }\n'
    '    s += x\n'
    '}\n'
    'println(s)\n'
)


SPECS = {
    'lel81060': (
        'Lisp-esque-language',
        'S-expression Lisp-like language with closures, lists/ranges, mutate, and print / CPython WASI',
        'https://github.com/Lel-Language/Lisp-esque-language',
        [
            (_LEL_CLOSURE, '15\n20\n'),
            (_LEL_FACT, '120\n'),
            (_LEL_LIST, '(4, 9, 16):3:16\n'),
            (emit_lel('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '(print "unclosed',
            '(mutate missing 1)',
            '(call 42 1)',
            '(print (/ 10 0))',
        ],
    ),
    'sigmaf81060': (
        'sigmaF',
        'Statically typed functional language with fn::type signatures, lists/tuples, and printLn / CPython WASI',
        'https://github.com/FabianVegaA/sigmaF',
        [
            (_SF_PRIME, 'true\n'),
            (_SF_QSORT, '[1, 2, 3, 4, 5]\n'),
            (_SF_TUPLE_SLICE, '(4, 6)\n[1, 3, 5, 7]\n'),
            (emit_sigmaf('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'printLn(1 + "bad")',
            'printLn(1 + 2.5)',
            'if true then { printLn("unclosed")',
            'printLn(missing_var)',
        ],
    ),
    'setl481060': (
        'setl4',
        'SPITBOL-hosted SETL4 set-theoretic language with sets, maps, sequences, iterators, and labels / CPython WASI',
        'https://github.com/setl4/setl4',
        [
            (_S4_LOOP, '75\n'),
            (_S4_SETS, '{5, 7, 11}|5|120\n'),
            (_S4_MAP, '2:3:20\n'),
            (emit_setl4('a\'b"c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a\'b"c\\d\nZ\n'),
        ],
        [
            '        :(no_such_label)\n',
            '        assert(0)\n',
            "        error('fatal')\n",
            "        output = 'unterminated\n",
        ],
    ),
    'score81060': (
        'score-language',
        'English-like imperative educational language with var/set, while/repeat/if-end, and print / CPython WASI',
        'https://github.com/chunrapeepat/score-language',
        [
            (_SC_SUM, '55\n'),
            (_SC_CTRL, '18\n'),
            (_SC_LOGIC, 'hello Chun:true\n'),
            (emit_score('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'if true\nprint "missing end"\n',
            'set undeclared = 1\n',
            'print 10 / 0\n',
        ],
    ),
    'nepalicode81060': (
        'NepaliCode',
        'Nepali-first indentation-based language with yedi/natra, jabasamma, ko_lagi, kaam/firta, and koshish / CPython WASI',
        'https://github.com/NepaliSource/NepaliCode',
        [
            (_NP_FIB, '55\n'),
            (_NP_LOOP, '12\n'),
            (_NP_TRY, 'caught sacho\ndone khali\n'),
            (emit_nepalicode('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'yedi sacho:\nprint("bad indent")\n',
            'print(unknown_ident)\n',
            'yedi sacho\n    print("missing colon")\n',
        ],
    ),
    'lighzy81060': (
        'lighzy-interpreter',
        'C-like imperative/functional language with let/var, fun closures, while, ++/--/+=, arrays, and print/println / CPython WASI',
        'https://github.com/QtLittleXu/lighzy-interpreter',
        [
            (_LZ_SORT, '[-21, -12, 9, 11, 12, 16, 32, 63, 85]\n'),
            (_LZ_CLOSURE, '12,11\n'),
            (_LZ_CTRL, '16\n'),
            (emit_lighzy('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'if (true) { println("unclosed")',
            'println(missing_var)',
            'let a = [1]\nprintln(a[5])',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81060a.py', k], tests, ref)
