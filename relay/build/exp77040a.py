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


def _escape_ralph_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        '(define-module relay\n'
        '  import: (ralph/format-out))\n\n'
        '(format-out "%s" "' + _escape_ralph_str(left) + D + _escape_ralph_str(right) + '")\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'ralph77040': ['ralph', 'Prefix-Dylan-inspired Lisp-1 dialect compiling to JS (define-module, define-function, define-macro, bind, %native) / QuickJS WASI'],
}

wrap = {'ralph77040': emit}

tests = {
    'ralph77040': [
        (
            '(define-module hello\n'
            '  import: (ralph/format-out)\n'
            '  export: (hello))\n\n'
            '(define-function hello (name)\n'
            '  (format-out "Hello, %s!" name))\n\n'
            '(hello "World")\n',
            'Hello, World!',
        ),
        (
            '; Macro, bind, #rest, and array literal test\n'
            '(define-macro when-ok (cond body)\n'
            '  `(if ,cond ,body #f))\n\n'
            '(define-function sum-rest (base #rest xs)\n'
            '  (if (empty? xs)\n'
            '      base\n'
            '      (+ base (first xs) (size xs))))\n\n'
            '(bind ((arr [10 20 30])\n'
            '       (v (when-ok #t (sum-rest (first arr) 5 6))))\n'
            '  (format-out "%d" v))\n',
            '17',
        ),
        (
            '(define-module math)\n'
            '(define-function math::square (n) (* n n))\n\n'
            '(bind ((x (math::square 4)))\n'
            '  (cond\n'
            '    ((< x 10) (format-out "small"))\n'
            '    (#t (. (%native "console") (log "val=%s" x)))))\n',
            'val=16\n',
        ),
    ],
}

bad = {
    'ralph77040': '(define-module broken\n(define-function f (x) (+ x 1)\n',
}


def register(reg):
    reg(
        'ralph77040',
        'qjs',
        ['--std', '--script', '/tools/exp77040a_ralph77040.js'],
        tests['ralph77040'],
        'https://github.com/turbolent/ralph',
    )
