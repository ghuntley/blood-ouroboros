D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, prog, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert prog.isascii() and prog.count(D) == 1
    res = Source(prog)
    res.raw = raw
    res.k = k
    return res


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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert res.count(D) == 1
    return res


def emit_karboscript(raw):
    if not raw.endswith('\n'):
        raise ValueError('karboscript out() wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'function main() {\n'
        '    out("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'karboscript85003')


def emit_py0(raw):
    if not raw.endswith('\n'):
        raise ValueError('py0 print() wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'py085003')


def emit_apexy(raw):
    if not raw.endswith('\n'):
        raise ValueError('Apexy print() wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'apexy85003')


def emit_nolang(raw):
    if not raw.endswith('\n'):
        raise ValueError('nolang print wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = '{\nprint "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n}\n'
    return _make_source(raw, prog, 'nolang85003')


def emit_matlan(raw):
    if not raw.endswith('\n'):
        raise ValueError('Matrix-Language print() wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'matlan85003')


def emit_intlang(raw):
    if not raw.endswith('\n'):
        raise ValueError('interpreted-lang-py out() wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'intlang85003')


wrap = {
    'karboscript85003': emit_karboscript,
    'py085003': emit_py0,
    'apexy85003': emit_apexy,
    'nolang85003': emit_nolang,
    'matlan85003': emit_matlan,
    'intlang85003': emit_intlang,
}


SPECS = {
    'karboscript85003': (
        'karboscript',
        'KarboScript imperative C-like language (function main, typed vars, arrays []/[]=, while/for/from-to-as, out) / QuickJS WASI',
        'https://github.com/karboosx/karboscript',
        [
            (
                'function main() {\n'
                '    int a = 1;\n'
                '    int b = 1;\n'
                '    while (b < 20) {\n'
                '        int c = b;\n'
                '        b = a + b;\n'
                '        a = c;\n'
                '        out(b);\n'
                '    }\n'
                '}\n',
                '2\n3\n5\n8\n13\n21\n',
            ),
            (
                'function main() {\n'
                '    int sum = 0;\n'
                '    from 1 to 5 as i {\n'
                '        for int j = 0; j < 2; j = j + 1; {\n'
                '            sum = sum + i + j;\n'
                '        }\n'
                '    }\n'
                '    if (sum > 20) {\n'
                '        out("big", sum);\n'
                '    } else {\n'
                '        out("small", sum);\n'
                '    }\n'
                '}\n',
                'big 24\n',
            ),
            (
                'function bump(int x) int {\n'
                '    return x + 200;\n'
                '}\n'
                'function main() {\n'
                '    array a = [10, 20];\n'
                '    a[] = 30;\n'
                '    a[1] = 25;\n'
                '    out(a[0], a[1], a[2], bump(50));\n'
                '}\n',
                '10 25 30 250\n',
            ),
        ],
        'function helper() {\n    out("no main");\n}\n',
    ),
    'py085003': (
        'py0',
        'Py0 C0-safety Python-like language (sticky type tags, hastag, requires/ensures \\res, loop_invariant, for/while, print) / QuickJS WASI',
        'https://github.com/vincent-qc/py0',
        [
            (
                'requires n >= 0\n'
                'ensures \\res >= 1\n'
                'def fact(n):\n'
                '  if n <= 1:\n'
                '    return 1\n'
                '  elif n == 2:\n'
                '    return 2\n'
                '  else:\n'
                '    return n * fact(n - 1)\n'
                '\n'
                'print(fact(5))\n',
                '120\n',
            ),
            (
                'total = 0\n'
                'loop_invariant x >= 0\n'
                'for x in range(5):\n'
                '  total = total + x\n'
                'tag_ok = hastag(total, int)\n'
                's = "py0"\n'
                'print(total, tag_ok, hastag(s, int))\n',
                '10 True False\n',
            ),
            (
                'ensures \\res is not None\n'
                'def mk():\n'
                '  v = None\n'
                '  v = "safe"\n'
                '  return v\n'
                '\n'
                'arr = [3, 6, 9]\n'
                'arr[1] = 12\n'
                'print(mk(), arr[1], len(arr))\n',
                'safe 12 3\n',
            ),
        ],
        'x = "tagged"\nx = 123\nprint(x)\n',
    ),
    'apexy85003': (
        'Apexy',
        'Apexy JS-transpiled scripting language (>> comments, set vars, arrays each/join/push/split, ->/=> arrows, class/extend, print) / QuickJS WASI',
        'https://github.com/asciidude/Apexy',
        [
            (
                '>> array helpers and both arrow styles\n'
                'set items = split("a,b", ",")\n'
                'push(items, "c")\n'
                'set out_arr = []\n'
                'each(items, (el) => {\n'
                '    push(out_arr, el + "!")\n'
                '})\n'
                'set dbl = x -> x * 2\n'
                'print(join(out_arr, "|"), dbl(7))\n',
                'a!|b!|c! 14\n',
            ),
            (
                'fn fib(n) {\n'
                '    if (n <= 1) { return n }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'set k = 0\n'
                'while (k < 10) {\n'
                '    k++\n'
                '    if (k == 6) { break }\n'
                '}\n'
                'print(k, fib(k))\n',
                '6 8\n',
            ),
            (
                'class Base {\n'
                '    fn init(v) { self.v = v }\n'
                '    fn calc() { return this.v + 1 }\n'
                '}\n'
                'class Sub extend Base {\n'
                '    fn calc() { return self.v * 3 }\n'
                '}\n'
                'set obj = new Sub(11)\n'
                'print(obj.calc())\n',
                '33\n',
            ),
        ],
        'undeclared = 42\nprint(undeclared)\n',
    ),
    'nolang85003': (
        'nolang-compiler',
        'Nolang brace-scoped language compiling to Python ({ ... }, function/return, var, if/else, while, print) / QuickJS WASI',
        'https://github.com/mkuzmik/nolang-compiler',
        [
            (
                '{\n'
                '    function factorial(a) {\n'
                '        if (a < 2) {\n'
                '            return 1;\n'
                '        }\n'
                '        return a * factorial(a - 1);\n'
                '    }\n'
                '    var input = 5;\n'
                '    print factorial(input);\n'
                '}\n',
                '120\n',
            ),
            (
                '{\n'
                "    function hello() {\n"
                "        print 'Hello world';\n"
                '    }\n'
                '    function countTo(x) {\n'
                '        var i = 1;\n'
                '        while (i < x) {\n'
                '            print i;\n'
                '            i = i + 1;\n'
                '        }\n'
                '    }\n'
                '    hello();\n'
                '    countTo(4);\n'
                '}\n',
                'Hello world\n1\n2\n3\n',
            ),
            (
                '{\n'
                '    function classify(n) {\n'
                '        if (n < 0) {\n'
                '            return "neg";\n'
                '        } else if (n == 0) {\n'
                '            return "zero";\n'
                '        } else {\n'
                '            return "pos";\n'
                '        }\n'
                '    }\n'
                '    var a = 7;\n'
                '    a = a - 7;\n'
                '    print classify(a);\n'
                '}\n',
                'zero\n',
            ),
        ],
        'print "missing outer braces";\n',
    ),
    'matlan85003': (
        'Matrix-Language',
        'Mat-Lan statically type-tagged matrix language ([a,b;c,d], [r,c] slicing, matrix/scalar ops, if/else, until, print) / QuickJS WASI',
        'https://github.com/RybaPila-IT/Matrix-Language',
        [
            (
                'main() {\n'
                '    A = [1, 2; 3, 4]\n'
                '    B = [2, 0; 1, 2]\n'
                '    C = A * B + 1\n'
                '    print(C)\n'
                '}\n',
                '[5, 5; 11, 9]\n',
            ),
            (
                'main() {\n'
                '    M = [10, 20; 30, 40]\n'
                '    M[1, 0] = 99\n'
                '    row = M[1, :]\n'
                '    i = 0\n'
                '    acc = 0\n'
                '    until (i < 2) {\n'
                '        acc = acc + row[0, i]\n'
                '        i = i + 1\n'
                '    }\n'
                '    print(acc)\n'
                '}\n',
                '139\n',
            ),
            (
                'fact(n) {\n'
                '    if (n <= 1) {\n'
                '        return 1\n'
                '    } else {\n'
                '        return n * fact(n - 1)\n'
                '    }\n'
                '}\n'
                'main() {\n'
                '    z = [0, 0; 0, 0]\n'
                '    if (!z and [1, 2] == [1, 2]) {\n'
                '        print(fact(6))\n'
                '    }\n'
                '}\n',
                '720\n',
            ),
        ],
        'main() {\n    x = "text"\n    x = 5\n}\n',
    ),
    'intlang85003': (
        'interpreted-lang-py',
        'Python-hosted scripting language (vars, Python-like string ops, lists/sizeof, if/elif/else/end, while/end, fn, class/init/this, out) / QuickJS WASI',
        'https://github.com/muhhae/interpreted-lang-py',
        [
            (
                '# string arithmetic and elif\n'
                's = "ha" * 3 + "!"\n'
                'x = 2\n'
                'if x == 1\n'
                '    out("one")\n'
                'elif x == 2\n'
                '    out(s)\n'
                'else\n'
                '    out("other")\n'
                'end\n',
                'hahaha!\n',
            ),
            (
                'fn sum_list(arr)\n'
                '    i = 0\n'
                '    acc = 0\n'
                '    while i < sizeof(arr)\n'
                '        acc = acc + arr[i]\n'
                '        i = i + 1\n'
                '    end\n'
                '    return acc\n'
                'end\n'
                'nums = [4, 5, 6]\n'
                'nums[1] = 10\n'
                'out(sum_list(nums))\n',
                '20\n',
            ),
            (
                'class Pair\n'
                '    fn init(a, b)\n'
                '        this.a = a\n'
                '        this.b = b\n'
                '    end\n'
                '    fn prod()\n'
                '        return this.a * this.b\n'
                '    end\n'
                'end\n'
                'p = Pair(6, 7)\n'
                'out(p.prod(), sizeof(p.funct_list()), sizeof(p.var_list()))\n',
                '42 2 2\n',
            ),
        ],
        'if 1 < 2\n    out("unclosed")\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp85003a_{k}.js'], tests, ref)
