"""Builder module for Wave 770 Lane 56 (exp77056a): BlooP, CHICKEN, quaint-lang, Rc, Windmill."""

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


# -----------------------------------------------------------------------------
# Wrap emitters
# -----------------------------------------------------------------------------

def emit_bloop(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        "DEFINE PROCEDURE ''EMIT'' [N]:\n"
        "BLOCK 0: BEGIN\n"
        "PRINT['"
        + left.replace("'", "''")
        + D
        + right.replace("'", "''")
        + "'];\n"
        "BLOCK 0: END.\n"
        "EMIT[1];\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def _esc_scheme_str(s):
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
            out.append(f'\\x{o:02x};')
        else:
            out.append(c)
    return ''.join(out)


def emit_chicken(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(display "' + _esc_scheme_str(left) + D + _esc_scheme_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def _emit_quaint_pieces(text):
    stmts = []
    buf = []
    for c in text:
        o = ord(c)
        if c == '\n':
            if buf:
                stmts.append('ps("' + ''.join(buf) + '");')
                buf = []
            stmts.append('pnl();')
        elif c == '"' or o < 32 and c != '\t' or o == 127:
            if buf:
                stmts.append('ps("' + ''.join(buf) + '");')
                buf = []
            stmts.append(f'cb[0] = {o}:byte; ps(&cb[0]);')
        else:
            buf.append(c)
    if buf:
        stmts.append('ps("' + ''.join(buf) + '");')
    return stmts


def emit_quaintlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = ['cb: byte[2]; cb[1] = 0:byte;']
    stmts.extend(_emit_quaint_pieces(left))
    stmts.append('ps("' + D + '");')
    stmts.extend(_emit_quaint_pieces(right))
    prog = 'entry {\n' + '\n'.join(stmts) + '\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_rc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "printf '%s' '" + left.replace("'", "''") + D + right.replace("'", "''") + "'\n"
    res = Source(prog)
    res.raw = raw
    return res


def emit_windmill(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Windmill print requires trailing newline')
    left, right = raw.split(D)
    special_bytes = sorted(
        {ord(c) for c in (left + right) if c == '"' or (ord(c) < 32 and c != '\t') or ord(c) == 127}
    )
    setup = []
    var_for = {}
    for idx, b in enumerate(special_bytes):
        vname = f'c{idx}'
        var_for[b] = vname
        setup.append(f'{vname} = "X"\n{vname}[0] = {b}\n')

    def format_line(ln, insert_mid=None):
        if insert_mid is not None:
            lpart, rpart = insert_mid
            return format_parts(lpart) + [f'"{D}"'] + format_parts(rpart)
        if not ln:
            return ['""']
        return format_parts(ln)

    def format_parts(seg):
        parts = []
        buf = []
        for ch in seg:
            o = ord(ch)
            if o in var_for:
                if buf:
                    parts.append('"' + ''.join(buf) + '"')
                    buf = []
                parts.append(var_for[o])
            else:
                buf.append(ch)
        if buf:
            parts.append('"' + ''.join(buf) + '"')
        return parts

    lines = raw[:-1].split('\n')
    out_lines = list(setup)
    for ln in lines:
        if D in ln:
            lp, rp = ln.split(D)
            # Keep D contiguous inside "..." when surrounding text has no special bytes
            l_clean = all(ord(c) not in var_for for c in lp)
            r_clean = all(ord(c) not in var_for for c in rp)
            if l_clean and r_clean:
                out_lines.append(f'print "{lp}{D}{rp}"\n')
            else:
                expr = []
                if l_clean:
                    expr.append(f'"{lp}{D}')
                else:
                    expr.extend(format_parts(lp))
                    expr.append(f'"{D}')
                if r_clean:
                    expr[-1] = expr[-1] + rp + '"'
                else:
                    expr[-1] = expr[-1] + '"'
                    expr.extend(format_parts(rp))
                out_lines.append('print ' + ' '.join(expr) + '\n')
        else:
            out_lines.append('print ' + ' '.join(format_line(ln)) + '\n')
    out_lines.append('halt = 1\n')
    prog = ''.join(out_lines)
    res = Source(prog)
    res.raw = raw
    return res


# -----------------------------------------------------------------------------
# Labels, Wraps, Tests, Bad, Registration
# -----------------------------------------------------------------------------

labels = {
    'bloop77056': [
        'BlooP',
        'Hofstadter 1979 primitive-recursive bounded-loop language (DEFINE PROCEDURE, BLOCK, LOOP AT MOST, ABORT LOOP, QUIT BLOCK, CELL, OUTPUT, PRINT) / CPython WASI',
    ],
    'chicken77056': [
        'CHICKEN',
        'CHICKEN R5RS/R7RS Scheme dialect (define, lambda, letrec, cond, call/cc, syntax-rules, #<< heredocs, print/display) / CPython WASI',
    ],
    'quaintlang77056': [
        'quaint-lang',
        'Statically typed C-like procedural language with first-class resumable quaint(...) coroutines (~, @, wait, *, [label], noint, ps/pnl) / CPython WASI',
    ],
    'rc77056': [
        'Rc',
        'Tom Duff Plan 9 / Version 10 Unix shell (list variables, ^ concatenation, if/if not, for, while, fn, ~ pattern match, echo/printf) / CPython WASI',
    ],
    'windmill77056': [
        'Windmill',
        'Circular branchless esolang (:label restart, io/halt control registers, string ASCII arrays, print/prompt) / CPython WASI',
    ],
}

wrap = {
    'bloop77056': emit_bloop,
    'chicken77056': emit_chicken,
    'quaintlang77056': emit_quaintlang,
    'rc77056': emit_rc,
    'windmill77056': emit_windmill,
}

tests = {
    'bloop77056': [
        (
            "DEFINE PROCEDURE ''HELLO-WORLD'' [N]:\n"
            "BLOCK 0: BEGIN\n"
            "  PRINT['Hello World']\n"
            "BLOCK 0: END.\n"
            "HELLO-WORLD[1];\n",
            'Hello World',
        ),
        (
            "DEFINE PROCEDURE ''FACTORIAL'' [N]:\n"
            "BLOCK 0: BEGIN\n"
            "  OUTPUT <= 1;\n"
            "  CELL(0) <= 1;\n"
            "  LOOP AT MOST N TIMES:\n"
            "  BLOCK 1: BEGIN\n"
            "    OUTPUT <= OUTPUT * CELL(0);\n"
            "    CELL(0) <= CELL(0) + 1;\n"
            "  BLOCK 1: END;\n"
            "BLOCK 0: END.\n"
            "PRINT[FACTORIAL[5], ',', FACTORIAL[0]];\n",
            '120,1',
        ),
        (
            "DEFINE PROCEDURE ''MINUS'' [M, N]:\n"
            "BLOCK 0: BEGIN\n"
            "  IF M < N, THEN:\n"
            "  QUIT BLOCK 0;\n"
            "  LOOP AT MOST M + 1 TIMES:\n"
            "  BLOCK 1: BEGIN\n"
            "    IF OUTPUT + N = M, THEN:\n"
            "    ABORT LOOP 1;\n"
            "    OUTPUT <= OUTPUT + 1;\n"
            "  BLOCK 1: END;\n"
            "BLOCK 0: END.\n"
            "DEFINE PROCEDURE ''DIFFSUM'' [A, B, C]:\n"
            "BLOCK 0: BEGIN\n"
            "  OUTPUT <= MINUS[A, B] + MINUS[B, C];\n"
            "BLOCK 0: END.\n"
            "PRINT[MINUS[10, 3], ':', MINUS[2, 5], ':', DIFFSUM[9, 4, 1]];\n",
            '7:0:8',
        ),
    ],
    'chicken77056': [
        (
            '(print "Hello, world!")\n',
            'Hello, world!\n',
        ),
        (
            '(define (fact n acc)\n'
            '  (if (= n 0) acc (fact (- n 1) (* n acc))))\n'
            '(define squares (map (lambda (x) (* x x)) \'(1 2 3 4)))\n'
            '(print (fact 6 1) " " (apply + squares))\n',
            '720 30\n',
        ),
        (
            '(define-syntax my-when\n'
            '  (syntax-rules ()\n'
            '    ((my-when test body ...)\n'
            '     (if test (begin body ...)))))\n'
            '(define found\n'
            '  (call/cc (lambda (exit)\n'
            '    (for-each (lambda (x) (my-when (> x 10) (exit x))) \'(3 7 14 20))\n'
            '    0)))\n'
            '(display #<<END\n'
            'hit=\n'
            'END\n'
            ')\n'
            '(print found)\n',
            'hit=14\n',
        ),
    ],
    'quaintlang77056': [
        (
            'entry {\n'
            '    fibq: quaint(u32) = ~fibonacci(8:u32);\n'
            '    s0: u8 = fibq@start;\n'
            '    wait fibq;\n'
            '    e1: u8 = fibq@end;\n'
            '    val: u32 = *fibq;\n'
            '    pu8(s0), ps(","), pu8(e1), ps(","), pu32(val), pnl();\n'
            '}\n'
            'fibonacci(n: u32): u32 {\n'
            '    if n == 0:u32 || n == 1:u32 {\n'
            '        return n;\n'
            '    } else {\n'
            '        return fibonacci(n - 1:u32) + fibonacci(n - 2:u32);\n'
            '    }\n'
            '}\n',
            '1,1,21\n',
        ),
        (
            'g: u32;\n'
            'entry {\n'
            '    q: quaint(u32) = ~worker(5:u32);\n'
            '    wait q until worker::phase_one;\n'
            '    p1: u8 = q@worker::phase_one;\n'
            '    p2: u8 = q@worker::phase_two;\n'
            '    res: u32 = *q;\n'
            '    pu8(p1), ps(":"), pu8(p2), ps(":"), pu32(res), ps(":"), pu32(g), pnl();\n'
            '}\n'
            'worker(x: u32): u32 {\n'
            '    noint {\n'
            '        g = x + 10:u32;\n'
            '    }\n'
            '    [phase_one]\n'
            '    g += 2:u32;\n'
            '    [phase_two]\n'
            '    return g * 2:u32;\n'
            '}\n',
            '1:0:34:17\n',
        ),
        (
            'type pair: struct(a: u32, b: u32);\n'
            'entry {\n'
            '    p: pair;\n'
            '    p.a = 12:u32;\n'
            '    p.b = 30:u32;\n'
            '    pp: ptr(pair) = &p;\n'
            '    arr1: byte[3];\n'
            '    arr1[0] = 79; arr1[1] = 75; arr1[2] = 0;\n'
            '    arr2: byte[3];\n'
            '    arr2 = arr1;\n'
            '    ps(&arr2[0]), ps("="), pu32(pp->a + pp->b), pnl();\n'
            '}\n',
            'OK=42\n',
        ),
    ],
    'rc77056': [
        (
            'echo Hello, world!\n',
            'Hello, world!\n',
        ),
        (
            'a=(x y)\n'
            'b=(1 2)\n'
            'c=$a^$b\n'
            'echo $#c $c(1) $c(2)\n'
            'if (~ $c(2) y*) {\n'
            '  echo matched\n'
            '}\n'
            'if not {\n'
            '  echo nope\n'
            '}\n',
            '2 x1 y2\nmatched\n',
        ),
        (
            'fn greet {\n'
            '  for (w in $*) {\n'
            '    echo hi^$w\n'
            '  }\n'
            '}\n'
            'if (false) {\n'
            '  echo bad\n'
            '}\n'
            'if not {\n'
            '  greet A B | cat\n'
            '}\n',
            'hiA\nhiB\n',
        ),
    ],
    'windmill77056': [
        (
            'Initialize counter\n'
            'i = 0\n'
            ':loop\n'
            'i = i + 1\n'
            'print i\n'
            'halt = i == 4\n',
            '1\n2\n3\n4\n',
        ),
        (
            'number = 97\n'
            'mod = 5\n'
            ':modulus\n'
            'io = number < mod\n'
            'print number\n'
            'halt = number < mod\n'
            'number = number - mod\n',
            '2\n',
        ),
        (
            'a = "fish"\n'
            'print a[0]\n'
            's = "Pin"\n'
            's[1] = "a"\n'
            'print s\n'
            'x = "ab"\n'
            'y = "cd"\n'
            'print x "" y\n'
            'halt = 1\n',
            '102\nPan\nabcd\n',
        ),
    ],
}

bad = {
    'bloop77056': (
        "DEFINE PROCEDURE ''BAD'' [N]:\n"
        "BLOCK 0: BEGIN\n"
        "  MU-LOOP:\n"
        "  BLOCK 1: BEGIN\n"
        "    OUTPUT <= OUTPUT + 1;\n"
        "  BLOCK 1: END;\n"
        "BLOCK 0: END.\n"
        "PRINT[BAD[1]];\n"
    ),
    'chicken77056': '(define x (+ 1 2)\n',
    'quaintlang77056': 'entry {\n  x: u32 = 1;\n}\n',
    'rc77056': "echo 'unterminated\n",
    'windmill77056': 'print "unterminated\nhalt = 1\n',
}


def register(reg):
    reg(
        'bloop77056',
        'python',
        ['-B', '/tools/exp77056a.py', 'bloop77056'],
        tests['bloop77056'],
        'https://en.wikipedia.org/wiki/BlooP_and_FlooP',
    )
    reg(
        'chicken77056',
        'python',
        ['-B', '/tools/exp77056a.py', 'chicken77056'],
        tests['chicken77056'],
        'https://en.wikipedia.org/wiki/Chicken_(Scheme_implementation)',
    )
    reg(
        'quaintlang77056',
        'python',
        ['-B', '/tools/exp77056a.py', 'quaintlang77056'],
        tests['quaintlang77056'],
        'https://github.com/bbu/quaint-lang',
    )
    reg(
        'rc77056',
        'python',
        ['-B', '/tools/exp77056a.py', 'rc77056'],
        tests['rc77056'],
        'https://pldb.io/concepts/rc.html',
    )
    reg(
        'windmill77056',
        'python',
        ['-B', '/tools/exp77056a.py', 'windmill77056'],
        tests['windmill77056'],
        'https://esolangs.org/wiki/Windmill',
    )
