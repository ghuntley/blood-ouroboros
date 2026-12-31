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


def _escape_c_double(s):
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


def emit_qter(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        ".registers {\n"
        "    A <- 3x3 builtin (30)\n"
        "}\n"
        "if solved A {\n"
        f'    halt "{_escape_c_double(left)}{D}{_escape_c_double(right)}"\n'
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_flintc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        "use Core.print\n\n"
        "def main():\n"
        f'    print("{_escape_c_double(left)}{D}{_escape_c_double(right)}");\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_revare(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = (
        "import IO/Console\n\n"
        "routine start()\n"
        f'    show("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
        "    return\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_bsn(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = f'println("{_escape_c_double(left)}{D}{_escape_c_double(right)}") rn\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_milho(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = f'(println "{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    else:
        left, right = raw.split(D)
        prog = f'(print "{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    res = Source(prog)
    res.raw = raw
    return res


def _brasic_seg(s, out_cmds):
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            if buf:
                out_cmds.append(f'STR "{"".join(buf)}"')
                buf = []
            out_cmds.extend(['CLR 0', f'ADD {o}', 'PRT 0', 'CLR 0'])
        else:
            buf.append(ch)
    if buf:
        out_cmds.append(f'STR "{"".join(buf)}"')


def emit_brasic(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cmds = []
    _brasic_seg(left, cmds)
    if cmds and cmds[-1].startswith('STR "') and cmds[-1].endswith('"'):
        cmds[-1] = cmds[-1][:-1] + D + '"'
    else:
        cmds.append(f'STR "{D}"')
    right_cmds = []
    _brasic_seg(right, right_cmds)
    if right_cmds and right_cmds[0].startswith('STR "'):
        cmds[-1] = cmds[-1][:-1] + right_cmds[0][5:]
        cmds.extend(right_cmds[1:])
    else:
        cmds.extend(right_cmds)
    prog = '\r\n'.join(cmds)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'qter79001': ['qter', 'Qter twisty-puzzle QAT/Q computer (.registers, .macro, cyclic inc/dec, solved-goto, 3x3 cube ops) / QuickJS WASI'],
    'flintc79001': ['flintc', 'Flint programming language (data/func/object composition, first-class fn[...], mut params, Core.print) / QuickJS WASI'],
    'revare79001': ['Revare', 'Revare programming language (entity/steal ownership, throw/try/when, checked & clamping arithmetic, IO/Console) / QuickJS WASI'],
    'bsn79001': ['bsn', 'Bussin (sno2/bsn) language subset (lit/be/rn, objects, non-capturing bruh functions, waffle/println) / QuickJS WASI'],
    'milho79001': ['milho-go', 'Milho Lisp-ish language (def/defn closures, if, str/println/prn, arithmetic & comparisons) / QuickJS WASI'],
    'brasic79001': ['brasic', 'Brasic CRLF BASIC/Assembly-to-BF language (ADD/SUB/LFT/RHT/WHL/END WHL/CPY/CLR/PRT/STR) / QuickJS WASI'],
}

wrap = {
    'qter79001': emit_qter,
    'flintc79001': emit_flintc,
    'revare79001': emit_revare,
    'bsn79001': emit_bsn,
    'milho79001': emit_milho,
    'brasic79001': emit_brasic,
}

tests = {
    'qter79001': [
        (
            ".registers {\n"
            "    A, B, C, D <- 3x3 builtin (30, 18, 10, 9)\n"
            "}\n"
            ".macro fib-shuffle {\n"
            "    ($R1:reg $R2:reg $R3:reg $counter:reg) => {\n"
            "        dec $counter\n"
            "        if solved $counter {\n"
            '            halt "The number is" $R1\n'
            "        }\n"
            "        while not-solved $R1 {\n"
            "            dec $R1\n"
            "            inc $R2\n"
            "            inc $R3\n"
            "        }\n"
            "    }\n"
            "}\n"
            "inc D inc D inc D inc D inc D inc D\n"
            "inc B\n"
            "loop {\n"
            "    fib-shuffle B A C D\n"
            "    fib-shuffle A C B D\n"
            "    fib-shuffle C B A D\n"
            "}\n",
            "The number is 8",
        ),
        (
            ".registers {\n"
            "    A <- 3x3 builtin (30)\n"
            "}\n"
            "inc A inc A\n"
            "dec A dec A\n"
            "if solved A {\n"
            '    halt "cube-zero"\n'
            "}\n"
            'halt "nonzero"\n',
            "cube-zero",
        ),
        (
            "Puzzles\n"
            "A: 3x3\n"
            "1 | R U R' U'\n"
            "2 | solved-goto UFR 5\n"
            "3 | repeat until UFR solved R U R' U'\n"
            "4 | halt until UF solved \"restored\"\n"
            '5 | halt "unexpected"\n',
            "restored",
        ),
    ],
    'flintc79001': [
        (
            "use Core.print\n\n"
            "def main():\n"
            '    print("Hello, World!\\n");\n',
            "Hello, World!\n",
        ),
        (
            "use Core.print\n\n"
            "data Wings:\n"
            "    u32 size;\n"
            "    u32 flight_time;\n\n"
            "data Legs:\n"
            "    u32 count;\n"
            "    f32 speed;\n\n"
            "func Fly requires(Wings w):\n"
            "    def fly():\n"
            '        print($"wings={w.size} time={w.flight_time}\\n");\n\n'
            "func Run requires(Legs l):\n"
            "    def run():\n"
            '        print($"legs={l.count}\\n");\n\n'
            "object Bird:\n"
            "    data: Wings, Legs;\n"
            "    func: Fly, Run;\n\n"
            "def main():\n"
            "    b := Bird{Wings{10, 100}, Legs{2, 1.5}};\n"
            "    b.run();\n"
            "    b.fly();\n",
            "legs=2\nwings=10 time=100\n",
        ),
        (
            "use Core.print\n\n"
            "def div(i32 x, i32 y) -> i32:\n"
            "    return x / y;\n\n"
            "def sub(i32 x, i32 y) -> i32:\n"
            "    return x - y;\n\n"
            "def bind_sub(mut fn[i32, i32 -> i32] c):\n"
            "    c = ::sub;\n\n"
            "def execute(fn[i32, i32 -> i32] c, i32 x, i32 y) -> i32:\n"
            "    return c(x, y);\n\n"
            "def main():\n"
            "    fn[i32, i32 -> i32] c = ::div;\n"
            "    i32 result = execute(c, 10, 2);\n"
            '    print($"result = {result}\\n");\n'
            "    bind_sub(c);\n"
            "    result = execute(c, 10, 2);\n"
            '    print($"result = {result}\\n");\n',
            "result = 5\nresult = 8\n",
        ),
    ],
    'revare79001': [
        (
            "import IO/Console\n\n"
            "routine start()\n"
            '    show("Hello from Revare!")\n'
            "    return\n",
            "Hello from Revare!\n",
        ),
        (
            "import IO/Console\n\n"
            "entity Resource\n"
            "    tag: S64\n\n"
            "routine consume(r: Resource)\n"
            '    show(f"consuming tag={r.tag}")\n'
            "    return\n\n"
            "routine start()\n"
            "    var b = Resource(tag: 7)\n"
            "    consume(r: steal b)\n"
            "    var level: U8 = 200\n"
            "    show(level +^ 100)\n"
            "    return\n",
            "consuming tag=7\n255\n",
        ),
        (
            "import IO/Console\n\n"
            "routine parse_digit(c: Char) -> S64\n"
            '    if "0123456789".lacks(c)\n'
            "        throw InvalidDigitError()\n"
            "    return c.to[Text]().to[S64]()\n\n"
            "routine start()\n"
            "    var d = try parse_digit(c: 'x')\n"
            "    when d\n"
            '        is None => show("not a digit")\n'
            '        else as n => show(f"digit {n}")\n'
            "    var ok = try parse_digit(c: '9')\n"
            "    when ok\n"
            '        is None => show("bad")\n'
            '        else as n => show(f"digit {n}")\n'
            "    return\n",
            "not a digit\ndigit 9\n",
        ),
    ],
    'bsn79001': [
        (
            "lit obj be {} rn\n"
            "obj.x be 42 rn\n"
            "waffle(obj.x)\n",
            "42\n",
        ),
        (
            "lit g be 24 rn\n"
            "bruh foo() {\n"
            "    bruh bar() {\n"
            "        g\n"
            "    }\n"
            "    bar\n"
            "}\n"
            "println(foo()())\n",
            "24\n",
        ),
        (
            '"comment literal"\n'
            'lit msg be "hello bsn" rn\n'
            "println(msg)\n",
            "hello bsn\n",
        ),
    ],
    'milho79001': [
        (
            "#!/bin/milho\n"
            "(def milho 10)\n"
            "(def sq_milho (* milho milho))\n"
            "(prn sq_milho)\n",
            "100\n",
        ),
        (
            "(defn buildHelloString (who)\n"
            '  (str "Hello " who "!"))\n'
            '(def userName "milho")\n'
            '(if (! (= userName ""))\n'
            "  (println (buildHelloString userName))\n"
            "  (exit 1)) ;; comment\n",
            "Hello milho!\n",
        ),
        (
            "(defn fact (n)\n"
            "  (if (<= n 1)\n"
            "    1\n"
            "    (* n (fact (- n 1)))))\n"
            "(prn (fact 6))\n",
            "720\n",
        ),
    ],
    'brasic79001': [
        (
            'STR "Hi"\r\nCLR 0\r\nADD 10\r\nPRT 0',
            "Hi\n",
        ),
        (
            "ADD 65\r\nPRT 0\r\nADD 1\r\nPRT 0\r\nSUB 2\r\nPRT 0",
            "AB@",
        ),
        (
            "ADD 3\r\nWHL 1\r\n  CPY 1\r\n  RHT 1\r\n  ADD 48\r\n  PRT 0\r\n  CLR 0\r\n  LFT 1\r\n  SUB 1\r\nEND WHL",
            "321",
        ),
    ],
}

bad = {
    'qter79001': ".registers {\n    A <- 3x3 builtin (30)\n}\ninc Z\n",
    'flintc79001': 'def main():\n    print("missing import\\n");\n',
    'revare79001': (
        "import IO/Console\n\n"
        "entity Resource\n"
        "    tag: S64\n\n"
        "routine consume(r: Resource)\n"
        "    return\n\n"
        "routine start()\n"
        "    var b = Resource(tag: 7)\n"
        "    consume(r: steal b)\n"
        "    show(b.tag)\n"
        "    return\n"
    ),
    'bsn79001': (
        "bruh foo() {\n"
        "    lit a be 24\n"
        "    bruh bar() {\n"
        "        a\n"
        "    }\n"
        "    bar\n"
        "}\n"
        "waffle(foo()())\n"
    ),
    'milho79001': '(exit 1)\n',
    'brasic79001': 'ADD 1\nPRT 0\n',
}


def register(reg):
    for k in ('qter79001', 'flintc79001', 'revare79001', 'bsn79001', 'milho79001', 'brasic79001'):
        ref = {
            'qter79001': 'github.com/qter-project/qter',
            'flintc79001': 'github.com/flint-lang/flintc',
            'revare79001': 'github.com/dj-lumiere/Revare',
            'bsn79001': 'github.com/sno2/bsn',
            'milho79001': 'github.com/milho-lang/milho-go',
            'brasic79001': 'github.com/fabrv/brasic',
        }[k]
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79001a_{k}.js'],
            tests[k],
            ref,
        )
