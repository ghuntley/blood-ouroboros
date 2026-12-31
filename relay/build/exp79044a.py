"""Builder module for Wave 790 Lane 44 (exp79044): cora, nimble, matz, Nagari, BrainClub, Aeon."""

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


def _escape_dquote(s):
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


def emit_cora(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        '(do\n'
        f'  (display "{_escape_dquote(left)}")\n'
        f'  (display "{D}")\n'
        f'  (display "{_escape_dquote(right)}"))\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_nimble(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        f'print("{_escape_dquote(left)}");\n'
        f'print("{D}");\n'
        f'print("{_escape_dquote(right)}");\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_matz(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        f'print("{_escape_dquote(left)}")\n'
        f'print("{D}")\n'
        f'print("{_escape_dquote(right)}")\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_nagari(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        f'print("{_escape_dquote(left)}", end="")\n'
        f'print("{D}", end="")\n'
        f'print("{_escape_dquote(right)}", end="")\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def _emit_bc_text(s):
    out = []
    buf = []

    def flush():
        if buf:
            out.append('."%s"' % ''.join(buf))
            buf.clear()

    for c in s:
        o = ord(c)
        if c == '\n':
            flush()
            out.append('CR')
        elif c == '"' or o < 32 or o == 127:
            flush()
            out.append(f'{o} EMIT')
        else:
            buf.append(c)
    flush()
    return ' '.join(out)


def emit_brainclub(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    l_code = _emit_bc_text(left)
    if l_code:
        parts.append(l_code)
    parts.append(f'."{D}"')
    r_code = _emit_bc_text(right)
    if r_code:
        parts.append(r_code)
    prog = ' '.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_aeon(raw):
    assert raw.count(D) == 1 and raw.isascii()
    lines = raw.split('\n')
    out = []
    if len(lines) == 1:
        out.append('%' + lines[0])
        out.append('.')
    else:
        out.append('v')
        for seg in lines[:-1]:
            out.append('%' + seg)
            out.append('.')
        if lines[-1]:
            out.append('^')
            out.append('%' + lines[-1])
            out.append('.')
    prog = '\n'.join(out) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'cora79044': ['cora', 'Lisp-1 with minimal kernel (quote, lambda, if, do), partial application, pattern match, func macro, and proper tail calls / QuickJS WASI'],
    'nimble79044': ['nimble', 'NIMBLE dynamically typed C-like language (fun, mut, while, if/else, arrays, floordiv) / QuickJS WASI'],
    'matz79044': ['matz', 'Linear algebra language with scaler/vector/matrix types, calcVec/calcMat ops, builtins, and typed functions / QuickJS WASI'],
    'nagari79044': ['Nagari', 'Python-inspired indented language with def, match/case, f-strings, range, and lists / QuickJS WASI'],
    'brainclub79044': ['BrainClub', 'High-level Forth-like client-brainfuck compiler language with : ;, ."...", VAR, INDEX/OUTDEX, and BEGIN loops / QuickJS WASI'],
    'aeon79044': ['Aeon', 'Dual-list (vertical functions + horizontal values) language with %, ., v/^, >/<, +, -, {=/{|/{[/{], and ( loops / QuickJS WASI'],
}

wrap = {
    'cora79044': emit_cora,
    'nimble79044': emit_nimble,
    'matz79044': emit_matz,
    'nagari79044': emit_nagari,
    'brainclub79044': emit_brainclub,
    'aeon79044': emit_aeon,
}

tests = {
    'cora79044': [
        (
            '(func mymap\n'
            '  f [] => []\n'
            '  f [x . y] => [(f x) . (mymap f y)])\n'
            '(println (mymap (+ 10) [1 2 3]))\n',
            '(11 12 13)\n',
        ),
        (
            '(func sumto\n'
            '  0 acc => acc\n'
            '  n acc => (sumto (- n 1) (+ acc n)))\n'
            '(let x (sumto 100 0)\n'
            '  (match (cons x 42)\n'
            '    (cons a b) (println (+ a b))))\n',
            '5092\n',
        ),
        (
            '(let f (lambda (x y) (+ (* x 2) y))\n'
            '  (let g (f 5)\n'
            '    (do\n'
            '      (display "res=")\n'
            '      (println (if (> (g 3) 10) (g 3) 0)))))\n',
            'res=13\n',
        ),
    ],
    'nimble79044': [
        (
            'import "core:math";\n'
            'fun collatz_conjecture(n) {\n'
            '    if (n % 2 == 0) {\n'
            '        n = floordiv(n, 2);\n'
            '        return n;\n'
            '    } else if (n % 2 == 1) {\n'
            '        n = 3 * n + 1;\n'
            '        return n;\n'
            '    }\n'
            '}\n'
            'mut n = 6;\n'
            'mut i = 0;\n'
            'mut li = [];\n'
            'while (n != 1) {\n'
            '    n = collatz_conjecture(n);\n'
            '    li[i] = n;\n'
            '    i += 1;\n'
            '}\n'
            'println(li);\n',
            '[3, 10, 5, 16, 8, 4, 2, 1]\n',
        ),
        (
            'fun fib(n) {\n'
            '    if (n <= 1) { return n; }\n'
            '    return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'println(fib(10));\n',
            '55\n',
        ),
        (
            'mut acc = 0;\n'
            'mut k = 1;\n'
            'while (k <= 5) {\n'
            '    if (k % 2 == 1 && k != 3) { acc += k * 10; }\n'
            '    else { acc += k; }\n'
            '    k += 1;\n'
            '}\n'
            'print("acc="); println(acc);\n',
            'acc=69\n',
        ),
    ],
    'matz79044': [
        (
            'vector A = [3, 4, 0]\n'
            'vector L = [1, 0, 0]\n'
            'calcVec C = A x L\n'
            'calc n = norm(A)\n'
            'print("cross:", C, "norm:", n, "\\n")\n',
            'cross: [0, 0, -4] norm: 5 \n',
        ),
        (
            'matrix D = [[2, 1], [1, 2]]\n'
            'calcMat S = D _ 2\n'
            'calc detD = determinant(D)\n'
            'print("*D.scale(2).values", "det=", detD, "\\n")\n',
            '[[4, 2], [2, 4]] det= 3 \n',
        ),
        (
            'function matFromVecs(vector A) -> matrix {\n'
            '    computeMatrix B = [A, A]\n'
            '    return B\n'
            '}\n'
            'vector V = [7, 8]\n'
            'result mat = matFromVecs(V)\n'
            'print("*mat.values", "\\n")\n',
            '[[7, 8], [7, 8]] \n',
        ),
    ],
    'nagari79044': [
        (
            'def fibonacci(n):\n'
            '    if n <= 1:\n'
            '        return n\n'
            '    return fibonacci(n - 1) + fibonacci(n - 2)\n'
            '\n'
            'for i in range(6):\n'
            '    print(f"{fibonacci(i)}", end=" ")\n'
            'print("")\n',
            '0 1 1 2 3 5 \n',
        ),
        (
            'def classify(x):\n'
            '    match x:\n'
            '        case 0:\n'
            '            return "zero"\n'
            '        case 1:\n'
            '            return "one"\n'
            '        case _:\n'
            '            return "many"\n'
            '\n'
            'print(classify(0), classify(1), classify(9))\n',
            'zero one many\n',
        ),
        (
            'nums = [1, 2, 3]\n'
            'nums.append(4)\n'
            'total = 0\n'
            'i = 0\n'
            'while i < len(nums):\n'
            '    total += nums[i]\n'
            '    i += 1\n'
            'print(total, end="!")\n',
            '10!',
        ),
    ],
    'brainclub79044': [
        (
            ': ADDPRINT + 48 + EMIT ;\n'
            '."Sum=" 3 4 ADDPRINT CR\n',
            'Sum=7\n',
        ),
        (
            '( LIVES 1 )VAR\n'
            '( WORD 4 )VAR\n'
            '7 ( ! )LIVES\n'
            '( 1- @ )LIVES 48 + EMIT\n'
            '2 INDEX 65 ( ! )WORD 2 INDEX ( OUTPUT @ )WORD DROP OUTDEX\n',
            '6A',
        ),
        (
            '1 BEGIN\n'
            '  DUP 48 + EMIT\n'
            '  1+\n'
            '  DUP 4 =\n'
            'UNTIL DROP CR\n',
            '123\n',
        ),
    ],
    'aeon79044': [
        (
            '%Hello\n'
            'v.>%World\n'
            '^.\n',
            'Hello\nWorld',
        ),
        (
            '%5\n'
            '+>%6\n'
            '{=<%EQ\n'
            'v.\n',
            'EQ\n',
        ),
        (
            '+++\n'
            '(.-#\n',
            '321',
        ),
    ],
}

bad = {
    'cora79044': '(if #t (+ 1 2)\n',
    'nimble79044': 'mut x = ;\n',
    'matz79044': 'vector A = [1, 2]\nvector B = [1, 2, 3]\ncalcVec C = A + B\n',
    'nagari79044': 'def broken(:\n    return 1\n',
    'brainclub79044': '."unterminated string\n',
    'aeon79044': '%notanumber\n+\n',
}


def register(reg):
    for k, (exact_name, _) in labels.items():
        ref_map = {
            'cora79044': 'https://github.com/tiancaiamao/cora',
            'nimble79044': 'https://github.com/namberino/nimble',
            'matz79044': 'https://github.com/chaqchase/matz',
            'nagari79044': 'https://github.com/ayanalamMOON/Nagari',
            'brainclub79044': 'https://esolangs.org/wiki/BrainClub',
            'aeon79044': 'https://esolangs.org/wiki/Aeon',
        }
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79044a_{k}.js'],
            tests[k],
            ref_map[k],
        )
