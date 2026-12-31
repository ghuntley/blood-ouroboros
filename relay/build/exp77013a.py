"""Wave 770 Lane 13 (`exp77013a`): icarus, Toy, x86 Assembly, Wave."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, prog, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(prog, str) and prog.isascii() and prog.count(D) == 1
    res = Source(prog)
    res.raw = raw
    res.k = k
    return res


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


def _esc_c_str(s):
    if (
        '\\' not in s
        and '"' not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and all(32 <= ord(c) <= 126 for c in s)
    ):
        return s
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


def emit_icarus(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        a, b = raw[:-1].split(D)
        prog = 'fn main()\n    println("' + _esc_c_str(a) + D + _esc_c_str(b) + '")\nend\n'
    else:
        a, b = raw.split(D)
        prog = 'fn main()\n    print("' + _esc_c_str(a) + D + _esc_c_str(b) + '")\nend\n'
    return _make_source(raw, prog, 'icarus77013')


def emit_toy(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Toy print requires trailing LF')
    a, b = raw[:-1].split(D)
    prog = 'print "' + _esc_c_str(a) + D + _esc_c_str(b) + '";\n'
    return _make_source(raw, prog, 'toy77013')


def emit_x86asm(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    prog = (
        '.text\n'
        '.globl main\n'
        'main:\n'
        '    movq $1, %rax\n'
        '    movq $1, %rdi\n'
        '    leaq msg_start(%rip), %rsi\n'
        '    leaq msg_end(%rip), %rdx\n'
        '    subq %rsi, %rdx\n'
        '    syscall\n'
        '    movq $60, %rax\n'
        '    movq $0, %rdi\n'
        '    syscall\n'
        '.data\n'
        'msg_start:\n'
        '    .ascii "' + _esc_c_str(a) + D + _esc_c_str(b) + '"\n'
        'msg_end:\n'
    )
    return _make_source(raw, prog, 'x86asm77013')


def emit_wave(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    prog = '~! STRT\n@/`"' + _esc_c_str(a) + D + _esc_c_str(b) + '"%\n!! END\n'
    return _make_source(raw, prog, 'wave77013')


labels = {
    'icarus77013': [
        'icarus',
        'mkfifo type-safe imperative language (fn, type, union, let, ::, Signed/Unsigned/Bool/String, if/else/end) / QuickJS WASI',
    ],
    'toy77013': [
        'Toy',
        'Ratstail91 C-like bytecode scripting language with optional types and lexical closures (var, fn, for, print) / QuickJS WASI',
    ],
    'x86asm77013': [
        'x86 Assembly',
        'AT&T/GAS x86-64 assembly subset (64/32-bit registers, .text/.data, leaq (%rip), jumps, call/ret, Linux syscall) / QuickJS WASI',
    ],
    'wave77013': [
        'Wave',
        'WhoeverKnew123 Wave esolang (~! STRT, !! END, /` output, #int/#str/#bool, &, if/elif/else, for, while) / QuickJS WASI',
    ],
}

wrap = {
    'icarus77013': emit_icarus,
    'toy77013': emit_toy,
    'x86asm77013': emit_x86asm,
    'wave77013': emit_wave,
}

tests = {
    'icarus77013': [
        (
            'fn is_div(a::Signed, b::Signed) -> Bool\n'
            '    let rem = a % b\n'
            '    return rem == 0s\n'
            'end\n'
            'fn fizzer(num::Signed)\n'
            '    let str = ""\n'
            '    if is_div(num, 3s)\n'
            '        str = concat(str, "Fizz")\n'
            '    end\n'
            '    if is_div(num, 5s)\n'
            '        str = concat(str, "Buzz")\n'
            '    end\n'
            '    if length(str) == 0s\n'
            '        println(num)\n'
            '    else\n'
            '        println(str)\n'
            '    end\n'
            'end\n'
            'fn fizzbuzz(from::Signed, to::Signed)\n'
            '    if from < to\n'
            '        fizzer(from)\n'
            '        from = from + 1s\n'
            '        fizzbuzz(from, to)\n'
            '    end\n'
            'end\n'
            'fn main()\n'
            '    fizzbuzz(1s, 16s)\n'
            'end\n',
            '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
        ),
        (
            'type Point\n'
            '    x::Unsigned\n'
            '    y::Unsigned\n'
            'end\n'
            'type Square\n'
            '    topleft::Point\n'
            '    width::Unsigned\n'
            'end\n'
            'type Rectangle\n'
            '    topleft::Point\n'
            '    bottomright::Point\n'
            'end\n'
            'type Circle\n'
            '    center::Point\n'
            '    radius::Unsigned\n'
            'end\n'
            'union Shape\n'
            '    circle::Circle\n'
            '    square::Square\n'
            '    rectangle::Rectangle\n'
            'end\n'
            'fn generate_shape() -> Shape\n'
            '    return Shape(Rectangle(Point(14u, 10u), Point(20u, 24u)))\n'
            'end\n'
            'fn main()\n'
            '    let s = generate_shape()\n'
            '    println(s)\n'
            'end\n',
            'Shape{Rectangle{Point{14, 10}, Point{20, 24}}}\n',
        ),
        (
            'fn fib(n::Signed) -> Signed\n'
            '    if n <= 1s\n'
            '        return n\n'
            '    else\n'
            '        return fib(n - 1s) + fib(n - 2s)\n'
            '    end\n'
            'end\n'
            'fn main()\n'
            '    println(fib(10s))\n'
            'end\n',
            '55\n',
        ),
    ],
    'toy77013': [
        (
            'fn makeCounter() {\n'
            '    var counter: Int = 0;\n'
            '    fn increment() {\n'
            '        return ++counter;\n'
            '    }\n'
            '    return increment;\n'
            '}\n'
            'var tally = makeCounter();\n'
            'for (var result = 0; result < 5; result = tally()) {\n'
            '    print result;\n'
            '}\n',
            '0\n1\n2\n3\n4\n',
        ),
        (
            'if (1 < 2) {\n'
            '    print "this will print to the console";\n'
            '} else {\n'
            '    print "this will not";\n'
            '}\n',
            'this will print to the console\n',
        ),
        (
            'fn gcd(a: Int, b: Int): Int {\n'
            '    while (b != 0) {\n'
            '        var t = a % b;\n'
            '        a = b;\n'
            '        b = t;\n'
            '    }\n'
            '    return a;\n'
            '}\n'
            'print "gcd=" + gcd(1071, 462);\n',
            'gcd=21\n',
        ),
    ],
    'x86asm77013': [
        (
            '.text\n'
            '.globl main\n'
            'main:\n'
            '    movq $1, %rax\n'
            '    movq $1, %rdi\n'
            '    leaq message(%rip), %rsi\n'
            '    movq $14, %rdx\n'
            '    syscall\n'
            '    movq $60, %rax\n'
            '    movq $0, %rdi\n'
            '    syscall\n'
            '.data\n'
            'message:\n'
            '    .string "Hello, world!\\n"\n',
            'Hello, world!\n',
        ),
        (
            '.text\n'
            '.globl main\n'
            'sum_to:\n'
            '    xorq %rax, %rax\n'
            '    movq $1, %rcx\n'
            'loop_start:\n'
            '    cmpq %rdi, %rcx\n'
            '    jg loop_done\n'
            '    addq %rcx, %rax\n'
            '    incq %rcx\n'
            '    jmp loop_start\n'
            'loop_done:\n'
            '    ret\n'
            'main:\n'
            '    movq $10, %rdi\n'
            '    call sum_to\n'
            '    cmpq $55, %rax\n'
            '    jne fail\n'
            '    leaq ok_msg(%rip), %rsi\n'
            '    movq $3, %rdx\n'
            '    jmp emit\n'
            'fail:\n'
            '    leaq err_msg(%rip), %rsi\n'
            '    movq $4, %rdx\n'
            'emit:\n'
            '    movq $1, %rax\n'
            '    movq $1, %rdi\n'
            '    syscall\n'
            '    movq $60, %rax\n'
            '    xorq %rdi, %rdi\n'
            '    syscall\n'
            '.data\n'
            'ok_msg:\n'
            '    .ascii "OK\\n"\n'
            'err_msg:\n'
            '    .ascii "BAD\\n"\n',
            'OK\n',
        ),
        (
            '.text\n'
            '.globl main\n'
            'main:\n'
            '    pushq $42\n'
            '    popq %rax\n'
            '    imulq $2, %rax, %rbx\n'
            '    subq $42, %rbx\n'
            '    cmpq $42, %rbx\n'
            '    je match\n'
            '    jmp done\n'
            'match:\n'
            '    movq $1, %rax\n'
            '    movq $1, %rdi\n'
            '    leaq banner(%rip), %rsi\n'
            '    movq $7, %rdx\n'
            '    syscall\n'
            'done:\n'
            '    movq $60, %rax\n'
            '    movq $0, %rdi\n'
            '    syscall\n'
            '.data\n'
            'banner:\n'
            '    .ascii "MATCH!\\n"\n',
            'MATCH!\n',
        ),
    ],
    'wave77013': [
        (
            '~! STRT\n'
            '@/`"Hello World"%\n'
            '!! END\n',
            'Hello World',
        ),
        (
            '~! STRT\n'
            '#int acc & 0%\n'
            'for (i, 1, 5, 1) :(\n'
            '    acc & acc + i%\n'
            ')%\n'
            '#str label & "sum="%\n'
            '@/`label + acc\\n\n'
            '!! END\n',
            'sum=15\n',
        ),
        (
            '~! STRT\n'
            '#int x & 2%\n'
            'if <(x) = (1)> :(\n'
            '    @/`"one"%\n'
            ') elif <(x) = (2)> :(\n'
            '    #int k & 3%\n'
            '    while <k > 0> :(\n'
            '        @/`k%\n'
            '        k & k - 1%\n'
            '    )%\n'
            ') else :(\n'
            '    @/`"other"%\n'
            ')%\n'
            '!! END\n',
            '321',
        ),
    ],
}

bad = {
    'icarus77013': 'fn main()\n    let x::Signed = "wrong"\nend\n',
    'toy77013': 'var x: Int = "wrong";\n',
    'x86asm77013': '.text\nmain:\n    jmp missing_label\n',
    'wave77013': '~! STRT\nif <True> :(\n    @/`"unclosed"%\n!! END\n',
}


def register(reg):
    reg(
        'icarus77013',
        'qjs',
        ['--std', '--script', '/tools/exp77013a_icarus77013.js'],
        tests['icarus77013'],
        'github.com/mkfifo/icarus',
    )
    reg(
        'toy77013',
        'qjs',
        ['--std', '--script', '/tools/exp77013a_toy77013.js'],
        tests['toy77013'],
        'github.com/Ratstail91/Toy',
    )
    reg(
        'x86asm77013',
        'qjs',
        ['--std', '--script', '/tools/exp77013a_x86asm77013.js'],
        tests['x86asm77013'],
        'pldb.io/concepts/x86-assembly.html',
    )
    reg(
        'wave77013',
        'qjs',
        ['--std', '--script', '/tools/exp77013a_wave77013.js'],
        tests['wave77013'],
        'esolangs.org/wiki/Wave',
    )
