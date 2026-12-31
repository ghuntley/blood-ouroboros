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


def emit_mk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'export Main(sys: &System): WriteError!void {\n'
        f'    s := "{_escape_dq(left)}{D}{_escape_dq(right)}"\n'
        '    try sys.Print("{s}")\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_typo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1 and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = (
        'import type { Print, Compute } from "./typo.ts";\n'
        'type Code = (\n'
        f'    Out: Print<"{_escape_dq(left)}{D}{_escape_dq(right)}">\n'
        ') => never;\n'
        'type Result = Compute<Code>;\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_pseudoengine2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1 and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = f'OUTPUT "{_escape_dq(left)}{D}{_escape_dq(right)}"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_latro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1 and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = (
        'module Program {\n'
        '    import Core\n'
        '    import IO\n'
        f'    main(_) = println("{_escape_dq(left)}{D}{_escape_dq(right)}")\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_emoticode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1 and '\0' not in raw
    left, right = raw.split(D)
    prog = f':S_"{_escape_dq(left)}{D}{_escape_dq(right)}" O_O :P :D -_-\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'mk79052': ['Mk-Lang', 'Systems language with structs, gen json.Codec, error unions (try/else), Arena Fmt, and defer / QuickJS WASI'],
    'typo79052': ['typo', 'TypeScript type-level language (Add, Sub, Mul, Div, Mod, IfElse, Print, Compute) / QuickJS WASI'],
    'pseudoengine279052': ['PseudoEngine2', 'Cambridge IGCSE/A-level pseudocode interpreter (OUTPUT, <-, IF, FOR, WHILE, REPEAT, FUNCTION) / QuickJS WASI'],
    'latro79052': ['latro', 'Typed functional language with modules, pattern-matching clauses, ADTs, structs, and switch / QuickJS WASI'],
    'emoticode79052': ['Emoticode', 'Emoticon Brainfuck derivative with repeaters (:N_), macros (:O_[m]..:|), strings (:S_"..."), and :q / QuickJS WASI'],
}

wrap = {
    'mk79052': emit_mk,
    'typo79052': emit_typo,
    'pseudoengine279052': emit_pseudoengine2,
    'latro79052': emit_latro,
    'emoticode79052': emit_emoticode,
}

tests = {
    'mk79052': [
        (
            'import std.json\n\n'
            'struct User {\n'
            '    export name: str\n'
            '    export role: ?str\n'
            '    export visits: u32\n'
            '}\n\n'
            'gen json.Codec(User)\n\n'
            'Welcome(a: &Arena, raw: str): json.Error!str from a {\n'
            '    user := try User.ParseJson(a, raw)\n'
            '    role := user.role else { "guest" }\n'
            '    return try a.Fmt("hello {user.name} ({role}), visit #{n}", (n: user.visits + 1))\n'
            '}\n\n'
            'export Main(sys: &System): json.Error|WriteError!void {\n'
            '    msg := try Welcome(sys.arena, "{\\"name\\":\\"Ada\\",\\"role\\":\\"admin\\",\\"visits\\":41}")\n'
            '    try sys.Print("{msg}\\n")\n'
            '}\n',
            'hello Ada (admin), visit #42\n',
        ),
        (
            'gpu ScaleBias(x: u32, scale: u32, bias: u32): u32 {\n'
            '    return x * scale + bias\n'
            '}\n\n'
            'RunDefer(sys: &System): void {\n'
            '    defer sys.Print("a\\n")\n'
            '    defer sys.Print("b")\n'
            '    var acc := 0\n'
            '    for i in 1..4 {\n'
            '        acc = acc + ScaleBias(i, 2, 1)\n'
            '    }\n'
            '    try sys.Print("sum={acc} defer=")\n'
            '}\n\n'
            'export Main(sys: &System): WriteError!void {\n'
            '    RunDefer(sys)\n'
            '}\n',
            'sum=15 defer=ba\n',
        ),
        (
            'import std.json\n\n'
            'struct Config {\n'
            '    export host: str\n'
            '    export tag: ?str\n'
            '}\n\n'
            'gen json.Codec(Config)\n\n'
            'export Main(sys: &System): WriteError!void {\n'
            '    cfg := try Config.ParseJson(sys.arena, "{\\"host\\":\\"local\\"}")\n'
            '    tag := cfg.tag else { "none" }\n'
            '    bad := Config.ParseJson(sys.arena, "{invalid") else Config(host: "fallback", tag: "ok")\n'
            '    try sys.Print("{cfg.host}:{tag}|{bad.host}\\n")\n'
            '}\n',
            'local:none|fallback\n',
        ),
    ],
    'typo79052': [
        (
            'import type { Add, Mul, Print, MakeNegative, Compute } from "./typo.ts";\n'
            'type Code = (\n'
            '    X: 10,\n'
            '    Y: 20,\n'
            '    Z: Add<typeof X, typeof Y>,\n'
            '    T: Mul<typeof Y, MakeNegative<typeof Z>>,\n'
            '    Px: Print<typeof X>,\n'
            '    Py: Print<typeof Y>,\n'
            '    Pz: Print<typeof Z>,\n'
            '    Pt: Print<typeof T>\n'
            ') => never;\n\n'
            'type Result = Compute<Code>;\n',
            '10\n20\n30\n-600\n',
        ),
        (
            'import type { Sub, Div, Mod, GreaterThan, LessThan, And, Or, Negate, IfElse, Print, Compute } from "./typo.ts";\n'
            'type Code = (\n'
            '    A: 23,\n'
            '    B: 3,\n'
            '    Q: Div<typeof A, typeof B>,\n'
            '    R: Mod<typeof A, typeof B>,\n'
            '    Flag: And<GreaterThan<typeof Q, 5>, Negate<LessThan<typeof R, 2>>>,\n'
            '    Msg: IfElse<typeof Flag, "yes", "no">,\n'
            '    P1: Print<typeof Q>,\n'
            '    P2: Print<typeof R>,\n'
            '    P3: Print<typeof Msg>\n'
            ') => never;\n'
            'type Result = Compute<Code>;\n',
            '7\n2\nyes\n',
        ),
        (
            'type Double<N> = Add<N, N>;\n'
            'type Code = (\n'
            '    S: "alpha",\n'
            '    N: Sub<5, Double<10>>,\n'
            '    Ok: IfElse<NotEqual<typeof N, 0>, "ok", "zero">,\n'
            '    P1: Print<typeof S>,\n'
            '    P2: Print<typeof N>,\n'
            '    P3: Print<typeof Ok>\n'
            ') => never;\n'
            'type Result = Compute<Code>;\n',
            'alpha\n-15\nok\n',
        ),
    ],
    'pseudoengine279052': [
        (
            'OUTPUT "Hello World!"\n'
            'OUTPUT 5 + 2 * 3\n'
            'OUTPUT LEFT("ABCD", 2)\n',
            'Hello World!\n11\nAB\n',
        ),
        (
            'FUNCTION SumEven(n : INTEGER) RETURNS INTEGER\n'
            '    DECLARE total : INTEGER\n'
            '    total <- 0\n'
            '    FOR i <- 1 TO n\n'
            '        IF i MOD 2 = 0 THEN\n'
            '            total <- total + i\n'
            '        ENDIF\n'
            '    NEXT i\n'
            '    RETURN total\n'
            'ENDFUNCTION\n'
            'OUTPUT SumEven(8)\n'
            'OUTPUT 23 DIV 3\n',
            '20\n7\n',
        ),
        (
            'DECLARE s : STRING\n'
            's <- "ABCD"\n'
            'DECLARE k : INTEGER\n'
            'k <- 0\n'
            'REPEAT\n'
            '    k <- k + 1\n'
            'UNTIL k = 3\n'
            'WHILE k < 4 DO\n'
            '    k <- k + 1\n'
            'ENDWHILE\n'
            'OUTPUT MID(s, 2, 2) & "|" & NUM_TO_STR(LENGTH(s)) & "|" & NUM_TO_STR(k)\n',
            'BC|4|4\n',
        ),
    ],
    'latro79052': [
        (
            'module Math {\n'
            '    fib : Int -> Int\n'
            '    fib(0) = 0\n'
            '    fib(1) = 1\n'
            '    fib(n) = fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'module Program {\n'
            '    import Core\n'
            '    import IO\n'
            '    import Math\n'
            '    main(_) = {\n'
            '        let v = switch (%([1, 2], [3, 4])) {\n'
            '            %(_, [a, b, c]) -> a + b + c\n'
            '            %([a, b], [_, c]) -> a + b + c\n'
            '            _ -> 0\n'
            '        }\n'
            '        println(fib(8) + v)\n'
            '    }\n'
            '}\n',
            '28\n',
        ),
        (
            'module Program {\n'
            '    import Core\n'
            '    import IO\n'
            '    type Optional<a> = | Present(a) | Absent\n'
            '    head([]) = Absent()\n'
            '    head(x@_) = Present(x)\n'
            '    main(_) = {\n'
            '        let Present(x) = head([10, 20])\n'
            '        let res = cond {\n'
            '            x == 10 -> "ten"\n'
            '            _ -> "other"\n'
            '        }\n'
            '        println(res)\n'
            '    }\n'
            '}\n',
            'ten\n',
        ),
        (
            'module Program {\n'
            '    import Core\n'
            '    import IO\n'
            '    type Person = struct {\n'
            '        Name : Char[]\n'
            '        Age : Int\n'
            '    }\n'
            '    adder(x) = fun(y) = x + y\n'
            '    main(_) = {\n'
            '        let p = Person %{ Name = "john"; Age = 42; }\n'
            '        let add5 = adder(5)\n'
            '        let msg = if (add5(6) == 11) p#Name "nope"\n'
            '        println(msg)\n'
            '    }\n'
            '}\n',
            'john\n',
        ),
    ],
    'emoticode79052': [
        (
            ':O_[pm]\n'
            ':P :D\n'
            ':|\n'
            ':72_:) :>_[pm] :105_:) :>_[pm] :10_:) :P\n',
            'Hi\n',
        ),
        (
            ':C :S_"Ignored\n" O_O :P :D -_- :l\n'
            ':S_"Hello, World!\\n"\n'
            'O_O :P :D -_-\n'
            'F_F\n',
            'Hello, World!\n',
        ),
        (
            ':q O_O :P :D -_-',
            ':q O_O :P :D -_-',
        ),
    ],
}

bad = {
    'mk79052': 'export Main(sys: &System): void {\n    x := 10\n    x = 20\n}\n',
    'typo79052': 'type Code = ( X: Add<typeof Missing, 1>, P: Print<typeof X> ) => never;\ntype R = Compute<Code>;\n',
    'pseudoengine279052': 'x <- 1 / 0\nOUTPUT x\n',
    'latro79052': 'module Program {\n    main(_) = {\n        let [x, y, z] = [1, 2]\n        x\n    }\n}\n',
    'emoticode79052': ':O_[unclosed] :)\n',
}


def register(reg):
    reg(
        'mk79052',
        'qjs',
        ['--std', '--script', '/tools/exp79052a_mk79052.js'],
        tests['mk79052'],
        'https://github.com/zerodayokay/Mk-Lang',
    )
    reg(
        'typo79052',
        'qjs',
        ['--std', '--script', '/tools/exp79052a_typo79052.js'],
        tests['typo79052'],
        'https://github.com/aliberro39109/typo',
    )
    reg(
        'pseudoengine279052',
        'qjs',
        ['--std', '--script', '/tools/exp79052a_pseudoengine279052.js'],
        tests['pseudoengine279052'],
        'https://github.com/SingularityT3/PseudoEngine2',
    )
    reg(
        'latro79052',
        'qjs',
        ['--std', '--script', '/tools/exp79052a_latro79052.js'],
        tests['latro79052'],
        'https://github.com/Zoetermeer/latro',
    )
    reg(
        'emoticode79052',
        'qjs',
        ['--std', '--script', '/tools/exp79052a_emoticode79052.js'],
        tests['emoticode79052'],
        'https://esolangs.org/wiki/Emoticode',
    )
