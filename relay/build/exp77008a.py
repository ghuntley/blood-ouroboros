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


def _escape_nax_sq(s):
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


def emit_nax(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        "import fmt\n\n"
        "fn main() {\n"
        f"    fmt.printf('%s', '{_escape_nax_sq(left)}{D}{_escape_nax_sq(right)}')\n"
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    res.k = 'nax77008'
    return res


def _emit_pinr_seg(seg):
    if '"' not in seg:
        return f'"{seg}"|' if seg else ''
    parts = seg.split('"')
    out = []
    for idx, p in enumerate(parts):
        if p:
            out.append(f'"{p}"|')
        if idx + 1 < len(parts):
            out.append('|"')
    return ''.join(out)


def emit_pinr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    chunks = []
    if '"' not in left:
        chunks.append(f'"{left}{D}')
    else:
        lp = left.split('"')
        for p in lp[:-1]:
            if p:
                chunks.append(f'"{p}"|')
            chunks.append('|"')
        chunks.append(f'"{lp[-1]}{D}')

    if '"' not in right:
        chunks.append(f'{right}"|')
    else:
        rp = right.split('"')
        chunks.append(f'{rp[0]}"|')
        for p in rp[1:]:
            chunks.append('|"')
            if p:
                chunks.append(f'"{p}"|')

    chunks.append(';')
    prog = ''.join(chunks)
    res = Source(prog)
    res.raw = raw
    res.k = 'pinr77008'
    return res


labels = {
    'nax77008': [
        'Nax',
        'Statically-typed systems language (import fmt, fn main, for/if, println, fmt.printf) / QuickJS WASI',
    ],
    'pinr77008': [
        "'Python' is not recognized",
        'Stack-based esolang (; : = ? @ | j "..." {...} _) with string literals and lambdas / QuickJS WASI',
    ],
}

wrap = {
    'nax77008': emit_nax,
    'pinr77008': emit_pinr,
}

tests = {
    'nax77008': [
        (
            "import fmt\n\nfn main() {\n    fmt.printf('hello nax\\n')\n}\n",
            'hello nax\n',
        ),
        (
            "pub fn sum(int n):int {\n"
            "    int total = 0\n"
            "    for int i = 1; i <= n; i += 1 {\n"
            "        total += i\n"
            "    }\n"
            "    return total\n"
            "}\n\n"
            "fn main() {\n"
            "    println(sum(100))\n"
            "}\n",
            '5050\n',
        ),
        (
            "import fmt\n\n"
            "fn fib(int n):int {\n"
            "    if n <= 1 { return n }\n"
            "    return fib(n - 1) + fib(n - 2)\n"
            "}\n\n"
            "fn main() {\n"
            "    vec<int> xs = [fib(7), (1 << 5) ^ 3]\n"
            "    fmt.printf('%d:%x\\n', xs[0], xs[1])\n"
            "}\n",
            '13:23\n',
        ),
        (
            emit_nax("a'b\\c\"d\n__INSERT_TABLE__").replace(D, 'Z'),
            "a'b\\c\"d\nZ",
        ),
    ],
    'pinr77008': [
        (
            '|H|e|l|l|o|,| |w|o|r|l|d|!',
            'Hello, world!',
        ),
        (
            '!"c""b""a"jl:!?[;]|jl',
            'abc',
        ),
        (
            '{"A"=||}{"B"|}_ _',
            'BAA',
        ),
        (
            emit_pinr('x"y""z\n__INSERT_TABLE__').replace(D, 'Q'),
            'x"y""z\nQ',
        ),
    ],
}

bad = {
    'nax77008': 'fn main() {\n    println(no_such_var)\n}\n',
    'pinr77008': '"unterminated string literal',
}


def register(reg):
    reg(
        'nax77008',
        'qjs',
        ['--std', '--script', '/tools/exp77008a_nax77008.js'],
        tests['nax77008'],
        'https://github.com/naxlang/nax',
    )
    reg(
        'pinr77008',
        'qjs',
        ['--std', '--script', '/tools/exp77008a_pinr77008.js'],
        tests['pinr77008'],
        'https://esolangs.org/wiki/%27Python%27_is_not_recognized',
    )
