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


def emit_radium(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Radium wrapper requires trailing LF')
    left, right = raw[:-1].split(D)

    def esc(s):
        return (
            s.replace('\\', '\\\\')
            .replace('"', '\\"')
            .replace('$', '\\$')
            .replace('\n', '\\n')
            .replace('\r', '\\r')
            .replace('\t', '\\t')
        )

    text = (
        'class Main {\n'
        '    fn start {\n'
        f'        println("{esc(left)}{D}{esc(right)}")\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, text, 'radium84009')


def emit_pyre(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    def esc(s):
        return (
            s.replace('\\', '\\\\')
            .replace('"', '\\"')
            .replace('\n', '\\n')
            .replace('\r', '\\r')
            .replace('\t', '\\t')
        )

    text = f'"{esc(left)}{D}{esc(right)}" print\n'
    return _make_source(raw, text, 'pyre84009')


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
    'radium84009': emit_radium,
    'pyre84009': emit_pyre,
}

# Radium positive controls
_RADIUM_OOP = (
    'class ClassWithOverload(myField: String) {\n'
    '    fn plus(toConcat: ClassWithOverload): ClassWithOverload {\n'
    '        return new ClassWithOverload(myField + ":" + toConcat.myField)\n'
    '    }\n'
    '}\n'
    'class StartPoint {\n'
    '    fn start {\n'
    '        val overLoad = new ClassWithOverload("hello") + new ClassWithOverload("world")\n'
    '        println(overLoad.myField)\n'
    '        functionWithNamedParameters(x1->25, x2->-25, y1->50, y2->-0xE)\n'
    '    }\n'
    '    fn functionWithNamedParameters(x1: Int, y1: Int, x2: Int, y2: Int) {\n'
    '        println("Created x1=" + x1 + " y1=" + y1 + " x2=" + x2 + " y2=" + y2)\n'
    '    }\n'
    '}\n'
)

_RADIUM_EXPR_EXC = (
    'class ExprControl {\n'
    '    fn start {\n'
    '        var tryResult = try {\n'
    '            throw new NullPointerException();\n'
    '            "notReturned"\n'
    '        } catch(e: NullPointerException) {\n'
    '            "return from NullPointer"\n'
    '        } catch(e: Exception) {\n'
    '            "other"\n'
    '        }\n'
    '        println(tryResult)\n'
    '        var shouldBeFive = if (1.plus(3) == 4) { 5 } else { 6 }\n'
    '        println(shouldBeFive)\n'
    '        println(functionWithTryAndReturn())\n'
    '        println(input(null))\n'
    '        println(input("ok"))\n'
    '    }\n'
    '    fn functionWithTryAndReturn(): Int {\n'
    '        try {\n'
    '            return 9;\n'
    '        } catch (e: Exception) {\n'
    '            return 2;\n'
    '        } finally {\n'
    '            if (true) { return 1 }\n'
    '        }\n'
    '    }\n'
    '    fn input(a: Any?): Any {\n'
    '        return a ?: "wasNull"\n'
    '    }\n'
    '}\n'
)

_RADIUM_INTERP_NUMS = (
    'class `VariableEscaping` {\n'
    '    var myField: Int = 0\n'
    '    get() { return field }\n'
    '    set(value) { field = value + 10 }\n'
    '    fn `start` {\n'
    '        myField = 5\n'
    '        assert(myField == 15, true)\n'
    '        var x: `String` = "Radium"\n'
    '        var `y` = `x`\n'
    '        var `import` = "ok"\n'
    '        `println`("hello $x \\${x} ${`y`} $import!")\n'
    '        println(03_4 + 0x0E + 0B01_011)\n'
    '        println(singleIntFunction())\n'
    '    }\n'
    '    fn singleIntFunction(): Int = 300\n'
    '}\n'
)

# PyRe positive controls
_PYRE_IF_ELIF = (
    '  1 2 + !foo\n'
    '  if foo 5 < do\n'
    '    "lt5:" print\n'
    'elif foo 6 = do\n'
    '    "eq6:" print\n'
    'else\n'
    '    "other:" print\n'
    'end\n'
    'if 3 5 + 8 = do\n'
    '    "8=(3+5)\\n" print\n'
    'end\n'
)

_PYRE_WHILE_CHAR = (
    '1 !foo\n'
    'while foo 5 < do\n'
    '    foo num2char putchar\n'
    '    foo++\n'
    'end\n'
    "'\\n' putchar\n"
    '1 5 while 2dup < do\n'
    '    swap dup 48 + putchar\n'
    '    1 +\n'
    '    swap\n'
    'end drop drop\n'
    "'\\n' putchar\n"
)

_PYRE_PROC_FIB = (
    'procedure next_fibonacci_pair a b -- c d in\n'
    '    b     !c\n'
    '    a b + !d\n'
    'end\n'
    '0 1\n'
    '6 !n\n'
    'while n 0 > do\n'
    '    next_fibonacci_pair\n'
    '    n--\n'
    'end\n'
    'drop\n'
    '# 6th fib pair starts at (8, 13); top after drop is 8 -> 56 + 8 = 64 (@) - 16 = 48? No: 8 -> print as digit!\n'
    'num2char putchar\n'
    "'\\n' putchar\n"
)

SPECS = {
    'radium84009': (
        'Radium',
        'JVM-inspired OOP/functional language with nullable types, operator overloading, and expression control flow / CPython WASI',
        'https://github.com/Altaflux/Radium',
        [
            (_RADIUM_OOP, 'hello:world\nCreated x1=25 y1=50 x2=-25 y2=-14\n'),
            (_RADIUM_EXPR_EXC, 'return from NullPointer\n5\n1\nwasNull\nok\n'),
            (_RADIUM_INTERP_NUMS, 'hello Radium ${x} Radium ok!\n53\n300\n'),
            (
                emit_radium('a"b\\c$x\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c$x\nd\nZ\n',
            ),
        ],
        [
            'class NoStart { fn helper { println("hi") } }\n',
            'class BadNull { fn start { notNullMethod(null) } fn notNullMethod(x: Int) { println(x) } }\n',
            'class BadSyntax { fn start { println("unterminated) } }\n',
            'class BadAssert { fn start { assert(1 == 2, true) } }\n',
        ],
    ),
    'pyre84009': (
        'pyre',
        'Stack-based programming language with procedures, variable bindings, and if/elif/else/while blocks / CPython WASI',
        'https://github.com/Bocchio/pyre',
        [
            (_PYRE_IF_ELIF, 'lt5:8=(3+5)\n'),
            (_PYRE_WHILE_CHAR, '1234\n1234\n'),
            (_PYRE_PROC_FIB, '8\n'),
            (
                emit_pyre('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'if 1 do "nonbool" print end\n',
            'print\n',
            '1 2 + unknown_word\n',
            'if 1 1 = do "unclosed" print\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84009a.py', k], tests, ref)
