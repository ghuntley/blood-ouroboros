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


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    return raw.split(D)


def emit_jancy(raw):
    left, right = _check_raw(raw)
    body = _escape_c_double(left) + D + _escape_c_double(right)
    prog = (
        'int main() {\n'
        f'    print("{body}");\n'
        '    return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_cyx2(raw):
    left, right = _check_raw(raw)
    body = _escape_c_double(left) + D + _escape_c_double(right)
    prog = (
        'def main() {\n'
        f'    print("{body}")\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_aski(raw):
    left, right = _check_raw(raw)
    body = _escape_c_double(left) + D + _escape_c_double(right)
    prog = (
        f'const payload = "{body}"\n\n'
        'extern fn _start {\n'
        '    $rax = 1\n'
        '    $rdi = 1\n'
        '    $rsi = payload\n'
        '    $rdx = sizeof(payload)\n'
        '    #syscall\n'
        '    $rax = 60\n'
        '    $rdi = 0\n'
        '    #syscall\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_liminate(raw):
    left, right = _check_raw(raw)
    body = _escape_c_double(left) + D + _escape_c_double(right)
    prog = (
        'about "table-emitter"\n'
        f'show "{body}"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def _emit_bc_seg(text):
    out = []
    buf = []
    for ch in text:
        if ch == '"':
            if buf:
                out.append('"' + ''.join(buf) + '"~')
                buf = []
            out.append('[-]++++++x--.[-]')
        elif ch == "'":
            if buf:
                out.append('"' + ''.join(buf) + '"~')
                buf = []
            out.append('[-]++++++x+++.[-]')
        else:
            buf.append(ch)
    if buf:
        out.append('"' + ''.join(buf) + '"~')
    return ''.join(out)


def emit_braincraft(raw):
    left, right = _check_raw(raw)
    prog = _emit_bc_seg(left) + f'"{D}"~' + _emit_bc_seg(right)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'jancy79012': ['jancy', 'Vladimir Kolesnikov Jancy statically typed C-family scripting language (structs, regex switch, interpolated strings) / QuickJS WASI'],
    'cyx279012': ['cyx2', 'flylai CYX2 SSA/register-VM scripting language (def functions, arrays, for/while/if, string/int +) / QuickJS WASI'],
    'aski79012': ['aski', 'pepsipu Aski modern-syntax low-level assembly language (const/let buffers, $reg/$*reg, sizeof, #syscall) / QuickJS WASI'],
    'liminate79012': ['liminate', 'R. Michael Thomas Liminate prose-as-syntax language (gather, filter, sum, define, require/forbid, choose) / QuickJS WASI'],
    'braincraft79012': ['Braincraft', 'Braincraft Cell-based BF derivative (x square, {/} inverse loops, string mode "~, time travel t/T/F, number mode n) / QuickJS WASI'],
}

wrap = {
    'jancy79012': emit_jancy,
    'cyx279012': emit_cyx2,
    'aski79012': emit_aski,
    'liminate79012': emit_liminate,
    'braincraft79012': emit_braincraft,
}

tests = {
    'jancy79012': [
        (
            'struct Point {\n'
            '    int x;\n'
            '    int y;\n'
            '}\n'
            'int sumSq(int a, int b) {\n'
            '    return a * a + b * b;\n'
            '}\n'
            'int main() {\n'
            '    Point p;\n'
            '    p.x = 3;\n'
            '    p.y = 4;\n'
            '    int acc = 0;\n'
            '    for (int i = 1; i <= 4; i++) {\n'
            '        acc += i;\n'
            '    }\n'
            '    printf("sq=%d acc=%d\\n", sumSq(p.x, p.y), acc);\n'
            '    return 0;\n'
            '}\n',
            'sq=25 acc=10\n',
        ),
        (
            'int main() {\n'
            '    string_t line = "item42=hello";\n'
            '    if (line =~ r"([a-z]+\\d+)=([a-z]+)") {\n'
            '        print($"key=$1 val=$2\\n");\n'
            '    }\n'
            '    switch ("bar99") {\n'
            '    case "foo":\n'
            '        print("no\\n");\n'
            '        break;\n'
            '    case r"bar(\\d+)":\n'
            '        print($"id:$1\\n");\n'
            '        break;\n'
            '    default:\n'
            '        print("other\\n");\n'
            '    }\n'
            '    return 0;\n'
            '}\n',
            'key=item42 val=hello\nid:99\n',
        ),
        (
            'int fib(int n) {\n'
            '    if (n <= 1) return n;\n'
            '    return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'int main() {\n'
            '    int i = 0;\n'
            '    while (i < 6) {\n'
            '        if (i % 2 == 0) {\n'
            '            printf("%d:%d ", i, fib(i));\n'
            '        }\n'
            '        i++;\n'
            '    }\n'
            '    print("\\n");\n'
            '    return 0;\n'
            '}\n',
            '0:0 2:1 4:3 \n',
        ),
    ],
    'cyx279012': [
        (
            'def main() {\n'
            '    for (i = 0; i < 6; i++) {\n'
            '        if (i == 3) { continue }\n'
            '        println(hello("World " + (i + 1)))\n'
            '        if (i == 4) { break }\n'
            '    }\n'
            '}\n\n'
            'def hello(str) {\n'
            '    a = ["H"]\n'
            '    a += "e";\n'
            '    return a[0] + a[1] + "llo " + str\n'
            '}\n',
            'Hello World 1\nHello World 2\nHello World 3\nHello World 5\n',
        ),
        (
            'def fib(n) {\n'
            '    if (n <= 1) { return n }\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'def main() {\n'
            '    arr = [0]\n'
            '    for (k = 1; k <= 6; k++) {\n'
            '        arr += fib(k)\n'
            '    }\n'
            '    for (k = 0; k < 7; k++) {\n'
            '        print(arr[k])\n'
            '        if (k < 6) { print(",") }\n'
            '    }\n'
            '    println("")\n'
            '}\n',
            '0,1,1,2,3,5,8\n',
        ),
        (
            'def main() {\n'
            '    s = ""\n'
            '    n = 6\n'
            '    while (n > 0) {\n'
            '        if (n % 2 == 0) {\n'
            '            s += "E"\n'
            '        } else {\n'
            '            s += "O"\n'
            '        }\n'
            '        n--\n'
            '    }\n'
            '    println(s)\n'
            '}\n',
            'EOEOEO\n',
        ),
    ],
    'aski79012': [
        (
            'const msg = "hi!"\n'
            'let buf: [byte, 4]\n\n'
            'extern fn _start {\n'
            '    $rdi = buf\n'
            '    $*rdi = 65\n'
            '    $rdi = buf + 1\n'
            '    $*rdi = 10\n'
            '    $rsi = msg\n'
            '    $rdx = sizeof(msg)\n'
            '    call(print)\n'
            '    $rsi = buf\n'
            '    $rdx = 2\n'
            '    call(print)\n'
            '    call(exit)\n'
            '}\n\n'
            'fn print {\n'
            '    $rax = 1\n'
            '    $rdi = 1\n'
            '    #syscall\n'
            '}\n\n'
            'fn exit {\n'
            '    $rax = 60\n'
            '    $rdi = 0\n'
            '    #syscall\n'
            '}\n',
            'hi!A\n',
        ),
        (
            'let out: [byte, 1]\n'
            'extern fn _start {\n'
            '    $rcx = 3\n'
            '    call(countdown)\n'
            '    $rax = 60\n'
            '    $rdi = 0\n'
            '    #syscall\n'
            '}\n'
            'fn countdown {\n'
            '    if $rcx > 0 {\n'
            '        $rdi = out\n'
            '        $*rdi = 48 + $rcx\n'
            '        $rax = 1\n'
            '        $rdi = 1\n'
            '        $rsi = out\n'
            '        $rdx = sizeof(out)\n'
            '        #syscall\n'
            '        $rcx = $rcx - 1\n'
            '        call(countdown)\n'
            '    }\n'
            '}\n',
            '321',
        ),
        (
            'const ok = "YES"\n'
            'const no = "NO"\n'
            'let chunks: [qword, 2]\n'
            'extern fn _start {\n'
            '    $rsi = 5\n'
            '    $rdi = 4\n'
            '    $rax = sizeof(chunks) + $rsi * 2 + $rdi\n'
            '    if $rax == 30 {\n'
            '        $rsi = ok\n'
            '        $rdx = sizeof(ok)\n'
            '    } else {\n'
            '        $rsi = no\n'
            '        $rdx = sizeof(no)\n'
            '    }\n'
            '    $rax = 1\n'
            '    $rdi = 1\n'
            '    #syscall\n'
            '}\n',
            'YES',
        ),
    ],
    'liminate79012': [
        (
            'gather the numbers from 1 to 10\n'
            'filter the numbers where each is above 5\n'
            'sum the numbers\n',
            '1, 2, 3, 4, 5, 6, 7, 8, 9, 10\n40\n',
        ),
        (
            'about "deontic-demo"\n'
            'define high-value: each is above 20\n'
            'remember base as 5\n'
            'assign total to base plus 3 multiplied by 6\n'
            'require total is high-value because "minimum threshold"\n'
            'forbid total is above 100 unless base is equal to 5\n'
            'show total\n',
            '23',
        ),
        (
            'gather the numbers from 1 to 6\n'
            'keep the numbers where each is below 5\n'
            'sort the numbers by reverse\n'
            'remember top as highest of numbers\n'
            'choose top is equal to 4: show "top=4\\n" otherwise: show "other\\n"\n'
            'count the numbers\n',
            '1, 2, 3, 4, 5, 6\ntop=4\n4\n',
        ),
    ],
    'braincraft79012': [
        (
            '+[-->-[>>+>-----<<]<--<---]>-.>>>+.>>..+++[.>]<<<<.+++.------.<<-.>>>>+.',
            'Hello, World!',
        ),
        (
            '+++x/[-]>++A.>++++++++++.[-]',
            '9C\n',
        ),
        (
            '"kiwi\'>n65n>[-]+++t<.>-F',
            'kiwiAAA',
        ),
    ],
}

bad = {
    'jancy79012': 'int main() { int x = 1 / 0; return x; }\n',
    'cyx279012': 'def helper() { println("no main") }\n',
    'aski79012': 'extern fn _start {\n    $rax = 1\n    $rdi = 1\n    $rsi = 0\n    $rdx = 5\n    #syscall\n}\n',
    'liminate79012': 'remember x as 3\nrequire x is above 10\n',
    'braincraft79012': '+++[>++<-',
}


def register(reg):
    reg(
        'jancy79012',
        'qjs',
        ['--std', '--script', '/tools/exp79012a_jancy79012.js'],
        tests['jancy79012'],
        'github.com/vovkos/jancy',
    )
    reg(
        'cyx279012',
        'qjs',
        ['--std', '--script', '/tools/exp79012a_cyx279012.js'],
        tests['cyx279012'],
        'github.com/flylai/cyx2',
    )
    reg(
        'aski79012',
        'qjs',
        ['--std', '--script', '/tools/exp79012a_aski79012.js'],
        tests['aski79012'],
        'github.com/pepsipu/aski',
    )
    reg(
        'liminate79012',
        'qjs',
        ['--std', '--script', '/tools/exp79012a_liminate79012.js'],
        tests['liminate79012'],
        'github.com/rmichaelthomas/liminate',
    )
    reg(
        'braincraft79012',
        'qjs',
        ['--std', '--script', '/tools/exp79012a_braincraft79012.js'],
        tests['braincraft79012'],
        'esolangs.org/wiki/Braincraft',
    )
