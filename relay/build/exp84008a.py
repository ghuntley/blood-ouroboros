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


def _esc_c_double(s):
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
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _esc_coyote(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '"':
            out.append('", 34, "')
        elif c == '#':
            out.append('", 35, "')
        elif c == '\n':
            out.append('", 10, "')
        elif c == '\r':
            out.append('", 13, "')
        elif c == '\t':
            out.append('", 9, "')
        elif o < 32 or o == 127:
            out.append(f'", {o}, "')
        else:
            out.append(c)
    return ''.join(out)


def emit_rss(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    el = _esc_c_double(left).replace('${', '\\${')
    er = _esc_c_double(right).replace('${', '\\${')
    prog = f'cmd main() {{\n    output "{el}{D}{er}"\n    return 0\n}}\n'
    return _make_source(raw, prog, 'rss84008')


def emit_luadaul(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('luadaul wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print("{_esc_c_double(left)}{D}{_esc_c_double(right)}")\n'
    return _make_source(raw, prog, 'luadaul84008')


def emit_bluestack(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bluestack wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'PRINT "{_esc_c_double(left)}{D}{_esc_c_double(right)}"\nHALT\n'
    return _make_source(raw, prog, 'bluestack84008')


def emit_yargi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Yargi wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'class Main {{\n    main() {{\n        write("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n    }}\n}}\n'
    return _make_source(raw, prog, 'yargi84008')


def emit_coyote(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'EXTERN printf\n\n'
        'NEW FUN main\n'
        'printf fmt msg\n'
        'RET 0\n\n'
        'NEW STR fmt %s\n'
        f'NEW STR msg {_esc_coyote(left)}{D}{_esc_coyote(right)}\n'
    )
    return _make_source(raw, prog, 'coyote84008')


def emit_jester(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Jester-Script wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'(println "{_esc_c_double(left)}{D}{_esc_c_double(right)}")\n'
    return _make_source(raw, prog, 'jester84008')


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
    'rss84008': emit_rss,
    'luadaul84008': emit_luadaul,
    'bluestack84008': emit_bluestack,
    'yargi84008': emit_yargi,
    'coyote84008': emit_coyote,
    'jester84008': emit_jester,
}

SPECS = {
    'rss84008': (
        'rust-shell-script',
        'Rust-like shell scripting language (cmd/fun, let, $(...), ${expr} interpolation, info/output, if/while/for) / CPython WASI',
        'https://github.com/rust-shell-script/rust-shell-script',
        [
            (
                'fun good_greeting(name) {\n'
                '    info "Running good_command ..."\n'
                '    output "hello, ${name}!"\n'
                '}\n\n'
                'cmd main() {\n'
                '    let good_ans = $(good_greeting "rust-shell-script")\n'
                '    info "${good_ans}"\n'
                '    return 0\n'
                '}\n',
                'Running good_command ...\nhello, rust-shell-script!\n',
            ),
            (
                'fun sum_range(limit) {\n'
                '    let acc = 0\n'
                '    for i in 1..=limit {\n'
                '        acc = acc + i\n'
                '    }\n'
                '    output "${acc}"\n'
                '}\n\n'
                'cmd main() {\n'
                '    let total = $(sum_range 10)\n'
                '    info "sum=${total}"\n'
                '    return 0\n'
                '}\n',
                'sum=55\n',
            ),
            (
                'cmd check_val(n) {\n'
                '    if n > 5 {\n'
                '        info "gt5:${n}"\n'
                '    } else {\n'
                '        info "le5:${n}"\n'
                '    }\n'
                '    return 0\n'
                '}\n\n'
                'cmd main() {\n'
                '    check_val 3\n'
                '    check_val 8\n'
                '    return 0\n'
                '}\n',
                'le5:3\ngt5:8\n',
            ),
            (
                emit_rss('a"b\\c\n${ok}\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\n${ok}\nZ\n',
            ),
        ],
        [
            'cmd error_command() {\n    do_something_failed\n}\ncmd main() {\n    error_command\n    return 0\n}\n',
            'cmd main() {\n    info "${missing}"\n    return 0\n}\n',
            'cmd main() {\n    info "unclosed\n',
        ],
    ),
    'luadaul84008': (
        'luadaul',
        'Daul functional expression-oriented language compiling to Lua (val/var, [...] tables, \\args -> ... lambdas, print) / CPython WASI',
        'https://github.com/TechnoJo4/luadaul',
        [
            (
                'val arr = [ 10, 20, 30 ]\n'
                'val tbl = [ "arr": arr ]\n'
                'val zeroindexed = [ 0: 7, 8, 9 ];\n'
                'print(tbl["arr"][2], zeroindexed[0], zeroindexed[2])\n',
                '20\t7\t9\n',
            ),
            (
                'val f1 = \\arg1, arg2 -> {\n'
                '    print(arg1)\n'
                '    arg1 + arg2\n'
                '}\n'
                'val f2 = \\x -> 1 + x\n'
                'val f3 = \\[ "a": "b" ]\n'
                'val f4 = \\{\n'
                '    print("f4")\n'
                '    f3()\n'
                '}\n'
                'val r = f1(4, f2(5))\n'
                'val m = f4()\n'
                'print(r, m["a"])\n',
                '4\nf4\n10\tb\n',
            ),
            (
                'var acc = 0\n'
                'var i = 1\n'
                'while i <= 5 {\n'
                '    acc = acc + (if i % 2 == 0 { i * 10 } else { i })\n'
                '    i = i + 1\n'
                '}\n'
                'print("acc=" .. tostring(acc))\n',
                'acc=69\n',
            ),
            (
                emit_luadaul('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'val y = 2\ny = 3\n',
            'print(unknown_ident)\n',
            'val bad = [\n',
        ],
    ),
    'bluestack84008': (
        'bluestack',
        'BlueStack push-down automaton stack language (INITSTACK/CURRENTSTACK/PUSH/POP/TOP/SWAP/DUP/COPY, ADD..MOD, JUMP, PRINT, HALT) / CPython WASI',
        'https://github.com/ayaan-momin/bluestack',
        [
            (
                'INITSTACK s1\n'
                'INITSTACK s2\n'
                'CURRENTSTACK s1\n'
                'PUSH 10\n'
                'PUSH 25\n'
                'ADD\n'
                'DUP\n'
                'TOP\n'
                'CURRENTSTACK s2\n'
                'COPY s1\n'
                'PUSH 7\n'
                'SUB\n'
                'TOP\n'
                'HALT\n',
                '35\n28\n',
            ),
            (
                'INITSTACK loop\n'
                'CURRENTSTACK loop\n'
                'PUSH 5\n'
                'STEP:\n'
                'TOP\n'
                'PUSH 1\n'
                'SUB\n'
                'JUMP.>0 STEP\n'
                'POP\n'
                'PRINT "done"\n'
                'HALT\n',
                '5\n4\n3\n2\n1\ndone\n',
            ),
            (
                'INITSTACK calc\n'
                'CURRENTSTACK calc\n'
                'PUSH 3\n'
                'PUSH 6\n'
                'PUSH 7\n'
                'MUL\n'
                'PUSH 5\n'
                'MOD\n'
                'DUP2\n'
                'ADD\n'
                'ADD\n'
                'SWAP\n'
                'SUB\n'
                'TOP\n'
                'HALT\n',
                '4\n',
            ),
            (
                emit_bluestack('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'INITSTACK s\nCURRENTSTACK s\nPUSH 5\nPUSH 0\nDIV\nHALT\n',
            'INITSTACK s\nCURRENTSTACK s\nPOP\nHALT\n',
            'BAD_OPCODE\nHALT\n',
        ],
    ),
    'yargi84008': (
        'Yargi',
        'Yargi statically typed OOP language (class/data class/interface, fun, if/else, when, for..in, while, write) / CPython WASI',
        'https://github.com/jorgegil96/Yargi',
        [
            (
                'class Calculator(int total) {\n'
                '    fun getTotal(): int {\n'
                '        return total;\n'
                '    }\n'
                '    fun add(int n) {\n'
                '        total = total + n;\n'
                '    }\n'
                '    fun sum(int a, int b): int {\n'
                '        return a + b;\n'
                '    }\n'
                '}\n\n'
                'class Main {\n'
                '    Calculator calc;\n'
                '    main() {\n'
                '        calc = Calculator(50);\n'
                '        write(calc.getTotal());\n'
                '        calc.add(30);\n'
                '        write(calc.getTotal());\n'
                '        write(calc.sum(2, 5));\n'
                '    }\n'
                '}\n',
                '50\n80\n7\n',
            ),
            (
                'interface Greeter {\n'
                '    fun greet();\n'
                '}\n\n'
                'class Person(int id, string name) : Greeter {\n'
                '    fun greet() {\n'
                '        write("Hi ", name, " #", id);\n'
                '    }\n'
                '}\n\n'
                'class Student(int id, string name, string major) : Person(id, name) {\n'
                '    fun greet() {\n'
                '        write("Student ", name, " in ", major);\n'
                '    }\n'
                '}\n\n'
                'class Main {\n'
                '    main() {\n'
                '        Person p;\n'
                '        Student s;\n'
                '        p = Person(1, "Jim");\n'
                '        s = Student(2, "Andy", "CS");\n'
                '        p.greet();\n'
                '        s.greet();\n'
                '    }\n'
                '}\n',
                'Hi Jim #1\nStudent Andy in CS\n',
            ),
            (
                'data class Pair(int a, int b)\n\n'
                'class Main {\n'
                '    main() {\n'
                '        int acc;\n'
                '        acc = 0;\n'
                '        for (i in 0..5) {\n'
                '            when {\n'
                '                i == 0 -> { acc = acc + 100; }\n'
                '                i > 2 -> { acc = acc + i; }\n'
                '                else -> { acc = acc + 1; }\n'
                '            }\n'
                '        }\n'
                '        Pair p;\n'
                '        p = Pair(acc, 42);\n'
                '        write("acc=", p.a, " b=", p.b);\n'
                '    }\n'
                '}\n',
                'acc=109 b=42\n',
            ),
            (
                emit_yargi('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'class Main {\n    main() {\n        int x;\n        x = "wrong";\n    }\n}\n',
            'data class Pair(int a, int b)\nclass Main {\n    main() {\n        Pair p;\n        p = Pair(1, 2);\n        p.a = 3;\n    }\n}\n',
            'interface I { fun req(); }\nclass Main : I {\n    main() {}\n}\n',
        ],
    ),
    'coyote84008': (
        'coyote',
        'Coyote BASIC-like compiled systems language (EXTERN, NEW INT/STR/FUN, [var], ASSIGN, ADD, IF/ELSE/ENDIF, LABEL/GOTO, RET, printf) / CPython WASI',
        'https://github.com/thecoder08/coyote',
        [
            (
                'EXTERN printf\n\n'
                'NEW FUN main\n'
                'LABEL fibloop\n'
                'ADD [counter] 1 counter\n'
                'ADD [a] [b] c\n'
                'ASSIGN a [b]\n'
                'ASSIGN b [c]\n'
                'printf msg [a]\n'
                'IF EQU [counter] 6\n'
                'RET 0\n'
                'ELSE\n'
                'GOTO fibloop\n'
                'ENDIF\n\n'
                'NEW STR msg %d", 10, "\n'
                'NEW INT a 1\n'
                'NEW INT b 1\n'
                'NEW INT c 0\n'
                'NEW INT counter 0\n',
                '1\n2\n3\n5\n8\n13\n',
            ),
            (
                'EXTERN printf\n\n'
                'NEW FUN greet arg1\n'
                'printf msg [arg1] [arg1]\n'
                'RET\n\n'
                'NEW FUN main\n'
                'greet [ch]\n'
                'RET 0\n\n'
                'NEW STR msg ch=%c hex=%x", 10, "\n'
                "NEW INT ch 'H'\n",
                'ch=H hex=48\n',
            ),
            (
                'EXTERN printf\n\n'
                'NEW FUN main\n'
                'IF GTR [x] 10\n'
                'printf fmt [x]\n'
                'ELSE\n'
                'printf fmt [y]\n'
                'ENDIF\n'
                'RET 0\n\n'
                'NEW STR fmt val=%d", 10, "\n'
                'NEW INT x 0x10\n'
                'NEW INT y 0b101\n',
                'val=16\n',
            ),
            (
                emit_coyote('a"b#c\n\t__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b#c\n\tZ\n',
            ),
        ],
        [
            'NEW FUN main\nprintf msg\nRET 0\nNEW STR msg hi\n',
            'NEW FUN main\nGOTO missing_lbl\nRET 0\n',
            'NEW BAD x 1\n',
        ],
    ),
    'jester84008': (
        'Jester-Script',
        'Jester-Script Lisp-inspired dynamic progn language (defun, set, +=, let dynamic scope, (1 2 3) lists, append, println) / CPython WASI',
        'https://github.com/MattanMohel/Jester-Script',
        [
            (
                '(defun sum (a b)\n'
                ' (+ a b))\n'
                '(set x (sum 2 5))\n'
                '(println x)\n'
                '(println undef_a undef_b)\n',
                '7\nnil nil\n',
            ),
            (
                '(set val 0)\n'
                '(set val-cpy val)\n'
                '(+= val 1)\n'
                '(println val-cpy val)\n'
                '(set lst (1 2 3))\n'
                '(set lst-cpy lst)\n'
                '(append 4 lst)\n'
                '(println lst-cpy)\n',
                '0 1\n(1 2 3 4)\n',
            ),
            (
                '(set x 0)\n'
                '(let ((x 10))\n'
                ' (println x))\n'
                '(println x)\n'
                '(defun fact (n)\n'
                ' (if (= n 0) 1 (* n (fact (- n 1)))))\n'
                '(println (fact 6))\n',
                '10\n0\n720\n',
            ),
            (
                emit_jester('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            '(+ "abc" 1)\n',
            '(/ 10 0)\n',
            '(println "unclosed"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84008a.py', k], tests, ref)
