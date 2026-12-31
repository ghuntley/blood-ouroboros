D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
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
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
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
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_c_double(s):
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
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_caiman_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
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
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def emit_caiman(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('caiman print wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_caiman_double(left) + D + _escape_caiman_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_animac(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '(display "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'caiman83003': [
        'caiman',
        'Caiman scripting language (let, maps, lists, each ... as ... end, pick ... => ... end, "{expr}" interpolation, print) / QuickJS WASI',
    ],
    'animac83003': [
        'Animac',
        'Animac non-RnRS Scheme engine (define/lambda/set!, {} begin-sugar, while, ==/mod, quasiquote, call/cc, syntax-rules, display) / QuickJS WASI',
    ],
}

wrap = {
    'caiman83003': emit_caiman,
    'animac83003': emit_animac,
}

tests = {
    'caiman83003': [
        (
            'let scores = {Ada: 91, Lin: 68, Kai: 84}\n'
            'each scores as name, score\n'
            '    let result = pick score\n'
            '        >= 90 => "excellent"\n'
            '        >= 70 => "pass"\n'
            '        else => "try again"\n'
            '    end\n'
            '    print("{name}: {result}")\n'
            'end\n'
            'let best = scores.values().max()\n'
            'print("Best score: {best}")\n',
            'Ada: excellent\nLin: try again\nKai: pass\nBest score: 91\n',
        ),
        (
            'fn fact(n)\n'
            '    if n <= 1\n'
            '        return 1\n'
            '    end\n'
            '    return n * fact(n - 1)\n'
            'end\n'
            'let total = 0\n'
            'each 1..=5 as i\n'
            '    total = total + i\n'
            'end\n'
            'print("fact={fact(5)},sum={total}")\n',
            'fact=120,sum=15\n',
        ),
        (
            'let nums = [3, 1, 4, 1, 5]\n'
            'let big = nums.filter(fn(x) return x >= 3 end)\n'
            'try\n'
            '    if big.sum() == 12\n'
            '        throw "ok"\n'
            '    end\n'
            'catch err\n'
            '    let joined = big.join("-")\n'
            '    print("{err}:{joined}")\n'
            'end\n',
            'ok:3-4-5\n',
        ),
    ],
    'animac83003': [
        (
            '(import List "list.scm")\n'
            '(native Math)\n'
            '(define sum 0)\n'
            '(define i 1)\n'
            '(while (<= i 100) {\n'
            '  (set! sum (+ sum i))\n'
            '  (set! i (+ i 1))\n'
            '})\n'
            '(display sum)\n'
            '(display ":")\n'
            '(display (List.reduce \'(1 2 3 4 5) + 0))\n'
            '(display ":")\n'
            '(display (List.filter \'(0 1 2 3) (lambda (x) (== 0 (mod x 2)))))\n'
            '(display ":")\n'
            '(display (List.map \'(-2 3) Math.abs))\n',
            '5050:15:(0 2):(2 3)',
        ),
        (
            '(define-syntax mylet\n'
            '  (syntax-rules ()\n'
            '    ((mylet ((name val) ...) body1 body2 ...)\n'
            '     ((lambda (name ...) body1 body2 ...) val ...))))\n'
            '(define free 100)\n'
            '(define foo (lambda () `(,free)))\n'
            '(define bar (lambda (free) (foo)))\n'
            '(mylet ((a "ok-") (b (bar 200)))\n'
            '  (display a)\n'
            '  (display b))\n',
            'ok-(100)',
        ),
        (
            '(define (search lst target)\n'
            '  (call/cc (lambda (exit)\n'
            '    (define (loop xs)\n'
            '      (if (null? xs)\n'
            '          "miss"\n'
            '          (if (== (car xs) target)\n'
            '              (exit target)\n'
            '              (loop (cdr xs)))))\n'
            '    (loop lst))))\n'
            '(display (search \'(10 20 30 40) 30))\n'
            '(display ":")\n'
            '(display (search \'(10 20 30 40) 99))\n',
            '30:miss',
        ),
    ],
}

bad = {
    'caiman83003': 'print(undefined_var)\n',
    'animac83003': '(display missing_symbol)\n',
}


def register(reg):
    reg(
        'caiman83003',
        'qjs',
        ['--std', '--script', '/tools/exp83003a_caiman83003.js'],
        tests['caiman83003'],
        'https://github.com/choterry77777-ux/caiman',
    )
    reg(
        'animac83003',
        'qjs',
        ['--std', '--script', '/tools/exp83003a_animac83003.js'],
        tests['animac83003'],
        'https://github.com/bd4sur/Animac',
    )
