D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _esc_wat_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o >= 127: out.append('\\%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    payload = _esc_wat_str(left) + D + _esc_wat_str(right)
    prog = (
        '(module\n'
        '  (import "wasi_snapshot_preview1" "fd_write" (func $fd_write (param i32 i32 i32 i32) (result i32)))\n'
        '  (memory (export "memory") 64)\n'
        f'  (data (i32.const 1024) "{payload}\\00")\n'
        '  (func (export "_start") (local $p i32)\n'
        '    ($p = 1024)\n'
        '    (block $done\n'
        '      (loop $scan\n'
        '        (br_if $done (i32.eqz (i32.load8_u %$p)))\n'
        '        ($p = (%$p + 1))\n'
        '        (br $scan)\n'
        '      )\n'
        '    )\n'
        '    (i32.store 0 1024)\n'
        '    (i32.store 4 (%$p - 1024))\n'
        '    (drop (call $fd_write 1 0 1 8))\n'
        '  )\n'
        ')\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'wah77055': [
        'wah',
        'Tom MacWright WebAssembly superset (infix * + - / == > < >= <=, (x = expr), %local, bare literals & type inference) / QuickJS WASI',
    ],
}

wrap = {'wah77055': emit}

tests = {
    'wah77055': [
        # 1. Integer infix arithmetic, (0 = 1) local assignment, %0 shorthand, bare ints, WASI fd_write
        (
            '(module\n'
            '  (import "wasi_snapshot_preview1" "fd_write" (func $fd_write (param i32 i32 i32 i32) (result i32)))\n'
            '  (memory (export "memory") 1)\n'
            '  (func (export "_start") (local i32) (local i32)\n'
            '    (0 = (6 * 7))\n'
            '    (1 = ((%0 / 10) + 48))\n'
            '    (i32.store8 100 %1)\n'
            '    (i32.store8 101 ((i32.rem_s %0 10) + 48))\n'
            '    (i32.store 0 100)\n'
            '    (i32.store 4 2)\n'
            '    (drop (call $fd_write 1 0 1 8))\n'
            '  )\n'
            ')\n',
            '42',
        ),
        # 2. f64 type-inferred infix expressions (%$a + %$b), comparisons, and branching
        (
            '(module\n'
            '  (import "wasi_snapshot_preview1" "fd_write" (func $fd_write (param i32 i32 i32 i32) (result i32)))\n'
            '  (memory (export "memory") 1)\n'
            '  (data (i32.const 64) "OKNO")\n'
            '  (func $fsum (param $a f64) (param $b f64) (result f64)\n'
            '    (%$a + %$b)\n'
            '  )\n'
            '  (func (export "_start") (local $v f64)\n'
            '    ($v = (call $fsum 1.5 2.5))\n'
            '    (if ((%$v * 2.0) == 8.0)\n'
            '      (then (i32.store 0 64))\n'
            '      (else (i32.store 0 66))\n'
            '    )\n'
            '    (i32.store 4 2)\n'
            '    (drop (call $fd_write 1 0 1 8))\n'
            '  )\n'
            ')\n',
            'OK',
        ),
        # 3. Recursive Fibonacci using wah infix comparisons and arithmetic
        (
            '(module\n'
            '  (import "wasi_snapshot_preview1" "fd_write" (func $fd_write (param i32 i32 i32 i32) (result i32)))\n'
            '  (memory (export "memory") 1)\n'
            '  (func $fib (param $n i32) (result i32)\n'
            '    (if (result i32) (%$n <= 1)\n'
            '      (then %$n)\n'
            '      (else ((call $fib (%$n - 1)) + (call $fib (%$n - 2))))\n'
            '    )\n'
            '  )\n'
            '  (func (export "_start") (local $r i32)\n'
            '    ($r = (call $fib 10))\n'
            '    (i32.store8 100 ((%$r / 10) + 48))\n'
            '    (i32.store8 101 ((i32.rem_s %$r 10) + 48))\n'
            '    (i32.store 0 100)\n'
            '    (i32.store 4 2)\n'
            '    (drop (call $fd_write 1 0 1 8))\n'
            '  )\n'
            ')\n',
            '55',
        ),
    ],
}

bad = {
    'wah77055': (
        '(module\n'
        '  (func (export "_start") (local $x i32)\n'
        '    ($x = (1 + 2.0))\n'
        '  )\n'
        ')\n'
    ),
}


def register(reg):
    reg(
        'wah77055',
        'qjs',
        ['--std', '--script', '/tools/exp77055b_wah77055.js'],
        tests['wah77055'],
        'https://github.com/tmcw/wah',
    )
