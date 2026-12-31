"""Wave 790 Lane 45 builder module: lizb and Glassman."""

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


def _escape_lizb_str(s):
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


def emit_lizb(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if right.endswith('\n'):
        prog = (
            '(print (cat "'
            + _escape_lizb_str(left)
            + '" "'
            + D
            + '" "'
            + _escape_lizb_str(right[:-1])
            + '"))\n'
        )
    else:
        prog = (
            '(js/process.stdout.write (cat "'
            + _escape_lizb_str(left)
            + '" "'
            + D
            + '" "'
            + _escape_lizb_str(right)
            + '"))\n'
        )
    res = Source(prog)
    res.raw = raw
    return res


def _emit_glassman_chunk(text, lines, cur_cell):
    buf = []
    for c in text:
        o = ord(c)
        if 32 <= o <= 126:
            buf.append(c)
        else:
            if buf:
                lines.append("They're calling her " + ''.join(buf))
                buf.clear()
            fwd = (o - cur_cell) % 256
            bwd = (cur_cell - o) % 256
            if fwd <= bwd:
                lines.extend(["And he's always in his head thinking too far ahead"] * fwd)
            else:
                lines.extend(["Don't be shy kid, make your own fate"] * bwd)
            lines.append("In front of fans rappin' fast")
            cur_cell = o
    if buf:
        lines.append("They're calling her " + ''.join(buf))
    return cur_cell


def emit_glassman(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = ["Let's paint a picture"]
    cur = 0
    cur = _emit_glassman_chunk(left, lines, cur)
    lines.append("They're calling her " + D)
    _emit_glassman_chunk(right, lines, cur)
    lines.append("Woppity wop")
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'lizb79045': [
        'lizb',
        'S-expression Lisp-like language (global, let, if, when, fun, f.*, stdlib, JS interop) / QuickJS WASI',
    ],
    'glassman79045': [
        'Glassman',
        "Song-lyric structured esolang (Let's paint a picture / Woppity wop, They're calling her, 8-bit tape) / QuickJS WASI",
    ],
}

wrap = {
    'lizb79045': emit_lizb,
    'glassman79045': emit_glassman,
}

tests = {
    'lizb79045': [
        (
            '(global fac (fun (n) (if (< n 1) 1 (* n (fac (- n 1))))))\n'
            '(print (fac 14))\n',
            '87178291200\n',
        ),
        (
            '(print (map (fun (n)\n'
            '  (when\n'
            '    (and (div n 3) (div n 5)) "fizzbuzz"\n'
            '    (div n 3) "fizz"\n'
            '    (div n 5) "buzz"\n'
            '    n))\n'
            '  (range 1 16)))\n',
            '[1,2,"fizz",4,"buzz","fizz",7,8,"fizz","buzz",11,"fizz",13,14,"fizzbuzz"]\n',
        ),
        (
            '(let (xs (where (f.x > x 2) (list 1 2 3 4 5))\n'
            '      fn (fun ((a b) c) (+ a b c)))\n'
            '  (print (pipe (reduce + 0 xs) (f.y fn (list 10 20) y))))\n',
            '42\n',
        ),
        (
            '(global d (dict "k" "ok"))\n'
            '(print (cat (d "k") ":" (len (split "a,b,c" ","))))\n',
            'ok:3\n',
        ),
    ],
    'glassman79045': [
        (
            "Let's paint a picture\n"
            "They're calling her Hello, world!\n"
            "Woppity wop\n",
            'Hello, world!',
        ),
        (
            "Let's paint a picture\n"
            + "\n".join(["And he's always in his head thinking too far ahead"] * 65) + "\n"
            + "Even if you think you're bullet proof\n"
            + "  A few years later when now it's prom season\n"
            + "  And he's always in his head thinking too far ahead\n"
            + "  You're in class\n"
            + "  Don't be shy kid, make your own fate\n"
            + "I am glass and so are you\n"
            + "A few years later when now it's prom season\n"
            + "In front of fans rappin' fast\n"
            + "And he's always in his head thinking too far ahead\n"
            + "In front of fans rappin' fast\n"
            + "Woppity wop\n",
            'AB',
        ),
        (
            "Let's paint a picture\n"
            "So nervously he looks around\n"
            "Even if you think you're bullet proof\n"
            "  They're calling her 1\n"
            "I am glass and so are you\n"
            "They're calling her 0\n"
            "Woppity wop\n",
            '0',
        ),
    ],
}

bad = {
    'lizb79045': '(print (+ 1 2\n',
    'glassman79045': (
        "Let's paint a picture\n"
        "Even if you think you're bullet proof\n"
        "They're calling her unclosed\n"
        "Woppity wop\n"
    ),
}


def register(reg):
    reg(
        'lizb79045',
        'qjs',
        ['--std', '--script', '/tools/exp79045a_lizb79045.js'],
        tests['lizb79045'],
        'https://github.com/wiwichips/lizb',
    )
    reg(
        'glassman79045',
        'qjs',
        ['--std', '--script', '/tools/exp79045a_glassman79045.js'],
        tests['glassman79045'],
        'https://esolangs.org/wiki/Glassman',
    )
