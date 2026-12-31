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


def _escape_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _escape_sq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print(('"
        + _escape_sq(a)
        + tag
        + _escape_sq(b)
        + "').replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_postfix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_dq(left) + D + _escape_dq(right) + '" print\n'
    return _make_source(raw, prog, 'postfix82055')


def emit_rig(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = (
            'puts :: (s: *u8) -> s32 #foreign libc;\n'
            'main :: () { puts("' + _escape_dq(left) + D + _escape_dq(right) + '"); }\n'
        )
    else:
        left, right = raw.split(D)
        prog = (
            'putchar :: (c: s32) -> s32 #foreign libc;\n'
            'print :: (s: string) { for s { putchar(it); } }\n'
            'main :: () { print("' + _escape_dq(left) + D + _escape_dq(right) + '"); }\n'
        )
    return _make_source(raw, prog, 'rig82055')


def emit_msl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "write('" + _escape_sq(left) + D + _escape_sq(right) + "')\nexit;\n"
    return _make_source(raw, prog, 'msl82055')


def emit_uttr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_dq(left) + D + _escape_dq(right) + '"\n'
    return _make_source(raw, prog, 'uttr82055')


labels = {
    'postfix82055': [
        'postfix',
        'Stack-based typed programming language (fun, :Int/:Str/:Flt/:Bool, i/, println/print) / CPython WASI',
    ],
    'rig82055': [
        'rig',
        'Jai-inspired compiled systems language (struct, multi-return, for/it, cast, #foreign libc) / CPython WASI',
    ],
    'msl82055': [
        'MaximusSL',
        'Maximus BBS C-like scripting language (integer/real/string, if/go to, for/break, sub/call, write) / CPython WASI',
    ],
    'uttr82055': [
        'uttr',
        'Purely functional JSON-processing language (pattern matching, guards, where, closures, json/str) / CPython WASI',
    ],
}

wrap = {
    'postfix82055': emit_postfix,
    'rig82055': emit_rig,
    'msl82055': emit_msl,
    'uttr82055': emit_uttr,
}

bad = {
    'postfix82055': [
        '"unterminated',
        '{ 1 2 +',
        '1 0 i/',
        'celsius-to-fahrenheit: (c :Int -> :Int) { c 9 * 5 i/ 32 + } fun "bad" celsius-to-fahrenheit',
        'nonexistent_word',
    ],
    'rig82055': [
        'main :: () { x := 1 / 0; }',
        'main :: () { a := .[1, 2]; x := a[5]; }',
        'main :: () { undefined_var = 3; }',
        'main :: () { puts("unterminated); }',
        'foo :: () { }',
    ],
    'msl82055': [
        "write('unterminated)\n",
        'integer x = 10 / 0\n',
        'go to missing_label\n',
        'call missing_sub\n',
        'integer x\nx = unknown_var + 1\n',
    ],
    'uttr82055': [
        '"unterminated',
        '1 / 0',
        '[1, 2][9]',
        'head (x:_) = x\nhead([])',
        'unknown_fn(42)',
    ],
}


def register(reg):
    postfix_tests = [
        (
            'celsius-to-fahrenheit: (celsius :Int -> :Int) {\n'
            '    celsius 9 * 5 i/ 32 +\n'
            '} fun\n'
            '"hello world!" println\n'
            '24 celsius-to-fahrenheit println\n',
            'hello world!\n75\n',
        ),
        (
            'fact: (n :Int -> :Int) {\n'
            '    n 2 < { 1 } { n n 1 - fact * } ifelse\n'
            '} fun\n'
            '6 fact println\n',
            '720\n',
        ),
        (
            'acc: 0 def\n'
            '10 20 + dup 5 - swap println println\n'
            '"sum=" "ok" str+ print\n',
            '30\n25\nsum=ok',
        ),
        (
            emit_postfix('row\t1\n__INSERT_TABLE__\nend').replace(D, 'VAL'),
            'row\t1\nVAL\nend',
        ),
    ]
    reg('postfix82055', 'python', ['-B', '/tools/exp82055a.py', 'postfix82055'], postfix_tests, 'https://github.com/alexander-koch/postfix')

    rig_tests = [
        (
            'putchar :: (c: s32) -> s32 #foreign libc;\n'
            'Item :: struct { name: string; price: int; }\n'
            'print :: (s: string) { for s { putchar(it); } }\n'
            'print_int :: (n: int) {\n'
            '    if n >= 10 { print_int(n / 10); }\n'
            '    putchar(cast(s32) (n % 10) + 48);\n'
            '}\n'
            'total_and_dearest :: (items: []Item) -> int, Item {\n'
            '    total := 0;\n'
            '    dearest := items[0];\n'
            '    for items {\n'
            '        total += it.price;\n'
            '        if it.price > dearest.price { dearest = it; }\n'
            '    }\n'
            '    return total, dearest;\n'
            '}\n'
            'main :: () {\n'
            '    cart : [3]Item = .[.{"bread", 3}, .{"cheese", 12}, .{"apples", 5}];\n'
            '    for item: cart {\n'
            '        print_int(it_index + 1);\n'
            '        print(". ");\n'
            '        print(item.name);\n'
            '        print("\\n");\n'
            '    }\n'
            '    total, dearest := total_and_dearest(cart);\n'
            '    print("total "); print_int(total);\n'
            '    print(", dearest: "); print(dearest.name); print("\\n");\n'
            '}\n',
            '1. bread\n2. cheese\n3. apples\ntotal 20, dearest: cheese\n',
        ),
        (
            'puts :: (s: *u8) -> s32 #foreign libc;\n'
            'main :: () { puts("Hello, World!"); }\n',
            'Hello, World!\n',
        ),
        (
            'putchar :: (c: s32) -> s32 #foreign libc;\n'
            'print_int :: (n: int) {\n'
            '    if n < 0 { putchar(45); print_int(-n); return; }\n'
            '    if n >= 10 { print_int(n / 10); }\n'
            '    putchar(cast(s32) (n % 10) + 48);\n'
            '}\n'
            'main :: () {\n'
            '    i := 1;\n'
            '    s := 0;\n'
            '    while i <= 6 {\n'
            '        if i == 4 { i += 1; continue; }\n'
            '        s += i * i;\n'
            '        i += 1;\n'
            '    }\n'
            '    print_int(s);\n'
            '}\n',
            '75',
        ),
        (
            emit_rig('no-nl:__INSERT_TABLE__').replace(D, 'OK'),
            'no-nl:OK',
        ),
    ]
    reg('rig82055', 'python', ['-B', '/tools/exp82055a.py', 'rig82055'], rig_tests, 'https://github.com/WoozChucky/rig')

    msl_tests = [
        (
            "string name = 'Guest'\n"
            "write('Hello, ', name, '!')\n"
            "pause\n"
            "exit;\n",
            'Hello, Guest!',
        ),
        (
            'integer result\n'
            'result = (10 - 4*2 / 4 + 13) * (((-15 - 20/5) * 2) - 25/5 + 6)\n'
            "write('Result: ', result, '\\n')\n"
            'exit;\n',
            'Result: -777\n',
        ),
        (
            'integer i, sum\n'
            'sum = 0\n'
            'for (i = 1; i <= 10; i = i + 1) {\n'
            '    if (i == 6) break\n'
            '    sum = sum + i\n'
            '}\n'
            'call double_sum\n'
            "write(sum, ':', str_find('MaximusSL', 'SL'))\n"
            'exit;\n'
            'sub double_sum\n'
            'sum = sum * 2\n'
            'ret\n',
            '30:7',
        ),
        (
            emit_msl("a'b;c\n__INSERT_TABLE__").replace(D, 'MSL'),
            "a'b;c\nMSL",
        ),
    ]
    reg('msl82055', 'python', ['-B', '/tools/exp82055a.py', 'msl82055'], msl_tests, 'https://github.com/andrei-ag/MaximusSL')

    uttr_tests = [
        (
            'a = "world"\n'
            '[x, y] = [10, 20]\n'
            'obj = {a: 1, ...{a: 2, b: 3, c: 4}, b: 5}\n'
            '{a: oa, c} = obj\n'
            '`hello $a$! $x + y$ $oa$ $c$ $json(items({k: 7}))$`\n',
            'hello world! 30 2 4 [["k",7]]',
        ),
        (
            'evenOrOdd(x)\n'
            '  | x % 2 == 0 = "even!"\n'
            '  | true = "odd!"\n'
            'head\n'
            '  (x:_) = x,\n'
            '  [] = null\n'
            'f(x) = g(x)\n'
            '  { g(n) = n * 3 }\n'
            'xs = 1 : 2 : [3, 4]\n'
            '`$head(xs)$:$evenOrOdd(f(3))$:$typeOf(xs)$`\n',
            '1:odd!:list',
        ),
        (
            'fact(n)\n'
            '  | n <= 1 = 1\n'
            '  | true = n * fact(n - 1)\n'
            'fn = [1 = "one", 2 = "two"]\n'
            '`$fact(5)$-$fn(2)$`\n',
            '120-two',
        ),
        (
            emit_uttr('prefix $not_interp$\n__INSERT_TABLE__').replace(D, 'UTTR'),
            'prefix $not_interp$\nUTTR',
        ),
    ]
    reg('uttr82055', 'python', ['-B', '/tools/exp82055a.py', 'uttr82055'], uttr_tests, 'https://github.com/carrotflakes/uttr')
