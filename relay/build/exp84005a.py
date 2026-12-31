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


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    i = 0
    while marker in left or marker in right:
        i += 1
        marker = f'@#{i}@'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


def emit_lainoa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lainoa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'lainoa84005')


def emit_stratac(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern int printf(string fmt, ...);\n'
        'int main() {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'stratac84005')


def emit_loa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Loa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'loa84005')


def emit_optifuck(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'optifuck84005')


def emit_squam(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('squam-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'squam84005')


wrap = {
    'lainoa84005': emit_lainoa,
    'stratac84005': emit_stratac,
    'loa84005': emit_loa,
    'optifuck84005': emit_optifuck,
    'squam84005': emit_squam,
}


SPECS = {
    'lainoa84005': (
        'lainoa',
        'Lainoa Monkey-style language (fun closures, auto-currying, nil, arrays/push, if/else, # comments, puts) / CPython WASI',
        'https://github.com/uesteibar/lainoa',
        [
            (
                '# Arithmetic, strings, conditionals and nil\n'
                'let one = 1\n'
                'let two = 2\n'
                'let five = one + two * 2\n'
                'let status = fun(age) {\n'
                '  if (age < 18) {\n'
                '    "little-adult"\n'
                '  } else {\n'
                '    "adult"\n'
                '  }\n'
                '}\n'
                'let skipped = if (false) { "never" }\n'
                'puts(five)\n'
                'puts(status(21))\n'
                'puts(status(17))\n'
                'puts(skipped)\n',
                '5\nadult\nlittle-adult\nnil\n',
            ),
            (
                'let result = 0\n'
                'let add = fun(a) {\n'
                '  let number = a\n'
                '  return fun(b) {\n'
                '    return number + b\n'
                '  }\n'
                '}\n'
                'let addFive = add(5)\n'
                'result = addFive(10)\n'
                'let greet = fun(greeting, name) {\n'
                '  puts(greeting + ", " + name + "!")\n'
                '}\n'
                'let hello_greeter = greet("Curried hello")\n'
                'hello_greeter("Lainoa")\n'
                'puts(result)\n',
                'Curried hello, Lainoa!\n15\n',
            ),
            (
                'let shopping_list = [\n'
                '  "milk",\n'
                '  "cereals",\n'
                '  "bread"\n'
                ']\n'
                'puts(shopping_list[0])\n'
                'puts(shopping_list[3])\n'
                'let updated = push(shopping_list, "chocolate")\n'
                'puts(updated[3])\n'
                'puts(len(shopping_list))\n'
                'puts(15 != 10)\n',
                'milk\nnil\nchocolate\n3\ntrue\n',
            ),
            (
                emit_lainoa('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'missing = 5;\n',
            'let f = fun(a) { return a + 1; }\nputs(f(1, 2))\n',
            'puts(1 + "two")\n',
        ],
    ),
    'stratac84005': (
        'stratac',
        'Strata statically-typed C/HLSL-style language (float4, ^T boxes, T? optionals, struct<T>/impl<T>, packs TArgs..., @meta, defer, printf) / CPython WASI',
        'https://github.com/StrataLanguage/stratac',
        [
            (
                'extern int printf(string fmt, ...);\n'
                'float4 add(ref float4 a, ref float4 b) {\n'
                '    return a + b;\n'
                '}\n'
                'struct Particle {\n'
                '    float4 pos;\n'
                '    Particle? next;\n'
                '};\n'
                'int main() {\n'
                '    float4 acc = float4(1.0, 2.0, 3.0, 4.0);\n'
                '    float4[] points = { float4(10.0, 20.0, 30.0, 40.0) };\n'
                '    for (uint i = 0; i < points.length; i++) {\n'
                '        acc = add(acc, points[i]);\n'
                '    }\n'
                '    ^Particle head = Particle { .pos = acc };\n'
                '    Particle? cur = head;\n'
                '    while (cur?) {\n'
                '        printf("pos = %d %d %d %d\\n", (int)(cur.pos.x), (int)(cur.pos.y), (int)(cur.pos.z), (int)(cur.pos.w));\n'
                '        cur = cur.next;\n'
                '    }\n'
                '    defer printf("done=%d\\n", (int)(acc.x + acc.y));\n'
                '    return 0;\n'
                '}\n',
                'pos = 11 22 33 44\ndone=33\n',
            ),
            (
                'extern int printf(string fmt, ...);\n'
                'struct number<T> {\n'
                '    T value;\n'
                '}\n'
                'impl number<T> {\n'
                '    T get_value(const ref number<T> self) { return self.value; }\n'
                '    void set_value(ref self, T value) { self.value = value; }\n'
                '}\n'
                'number<T> make_number<T>(T value) {\n'
                '    number<T> num;\n'
                '    num.set_value(value);\n'
                '    return num;\n'
                '}\n'
                'int main() {\n'
                '    number<int> a = make_number<int>(42);\n'
                '    var b = number<float> { .value = 1.5f };\n'
                '    const var limit = 64;\n'
                '    printf("%d %.1f %d\\n", a.get_value(), b.get_value(), limit);\n'
                '    return 0;\n'
                '}\n',
                '42 1.5 64\n',
            ),
            (
                'extern int printf(string fmt, ...);\n'
                'struct Item { int v; }\n'
                'impl Item {\n'
                '    void drop(ref self) { printf("drop(%d)\\n", self.v); }\n'
                '}\n'
                '@meta bool droppable(type T) {\n'
                '    return @has_function(T, drop);\n'
                '}\n'
                'void maybe_drop<T>(*T ptr) {\n'
                '    if (@droppable(T)) { ptr.drop(); }\n'
                '}\n'
                'void print_all<T, Rest...>(T first, Rest... rest) {\n'
                '    printf("arg=%d\\n", first);\n'
                '    if (rest.length > 0) {\n'
                '        print_all<Rest...>(rest...);\n'
                '    }\n'
                '}\n'
                'int main() {\n'
                '    Item it = Item { .v = 9 };\n'
                '    maybe_drop<Item>(it);\n'
                '    print_all<int, int, int>(7, 8, 9);\n'
                '    return 0;\n'
                '}\n',
                'drop(9)\narg=7\narg=8\narg=9\n',
            ),
            (
                emit_stratac('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'extern int printf(string fmt, ...);\nint main() {\n    const var x = 1;\n    x = 2;\n    return 0;\n}\n',
            'int main() {\n    var x;\n    return 0;\n}\n',
            'int main() {\n    printf("undeclared\\n");\n    return 0;\n}\n',
        ],
    ),
    'loa84005': (
        'Loa',
        'Loa indentation-block interpreted language (print, variables, arithmetic, while loops, if/else if/else) / CPython WASI',
        'https://github.com/wavefnd-labs/Loa',
        [
            (
                'print("Hello, world!")\n'
                'x = 10\n'
                'y = 20\n'
                'print(x + y * 2)\n',
                'Hello, world!\n50\n',
            ),
            (
                'x = 1\n'
                'acc = 1\n'
                'while (x <= 5):\n'
                '    acc = acc * x\n'
                '    print(x)\n'
                '    x = x + 1\n'
                'print(acc)\n',
                '1\n2\n3\n4\n5\n120\n',
            ),
            (
                'x = 5\n'
                'y = 10\n'
                'if (x < y):\n'
                '    print("x is smaller than y")\n'
                'else if (x == y):\n'
                '    print("x and y are equal")\n'
                'else:\n'
                '    print("x is greater than y")\n'
                'if (x > y):\n'
                '    print("no")\n'
                'else if (x == 5 and y == 10):\n'
                '    print("matched")\n',
                'x is smaller than y\nmatched\n',
            ),
            (
                emit_loa('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'if (true):\nprint(1)\n',
            'print(missing_var)\n',
            'print("bad" * 3)\n',
        ],
    ),
    'optifuck84005': (
        'Optifuck',
        'Optifuck Brainfuck-targeting 8-bit unsigned cell language (cell, =/+=/ -=/ /=, if, repeat, while, print) / CPython WASI',
        'https://github.com/hedgeg0d/Optifuck',
        [
            (
                'cell a = 15\n'
                'cell b = a\n'
                'a += 20\n'
                '// a = 35\n'
                'a -= 3\n'
                '// a = 32\n'
                'a /= 8\n'
                '// a = 4\n'
                'if(a) {\n'
                '    print("a is positive!")\n'
                '    a = 0\n'
                '}\n'
                'if(a) {\n'
                '    print("still positive")\n'
                '}\n',
                'a is positive!',
            ),
            (
                'cell a = 3\n'
                'repeat(a) {\n'
                '    a -= 1\n'
                '}\n'
                'repeat(5) {\n'
                '    a += 4\n'
                '}\n'
                '// a is 20\n'
                'cell b = 6\n'
                'while(b) {\n'
                '    b -= 2\n'
                '    print("$")\n'
                '}\n'
                'a /= 5\n'
                'repeat(a) {\n'
                '    print("*")\n'
                '}\n',
                '$$$****',
            ),
            (
                'cell x = 250\n'
                'x += 10\n'
                '// wraps mod 256 -> 4\n'
                'while(x) {\n'
                '    x -= 1\n'
                '    print("#")\n'
                '}\n',
                '####',
            ),
            (
                emit_optifuck('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'cell a = 1\ncell a = 2\n',
            'undeclared += 1\n',
            'cell a = 10\na /= 0\n',
        ],
    ),
    'squam84005': (
        'squam-lang',
        'Squam statically-typed Rust-like scripting language (fn, let, |x| closures, arrays, arr_map, println) / CPython WASI',
        'https://github.com/Squ-am/squam-lang',
        [
            (
                'fn main() {\n'
                '    let numbers = [1, 2, 3, 4, 5];\n'
                '    let doubled = arr_map(numbers, |x| x * 2);\n'
                '    println(doubled); // [2, 4, 6, 8, 10]\n'
                '}\n',
                '[2, 4, 6, 8, 10]\n',
            ),
            (
                'let x = 42\n'
                'println(x * 2)\n'
                'fn greet(name) { println("Hello, " + name) }\n'
                'greet("World")\n',
                '84\nHello, World\n',
            ),
            (
                'fn make_scaler(k) {\n'
                '    return |v| v * k + 1;\n'
                '}\n'
                'fn main() {\n'
                '    let f = make_scaler(3);\n'
                '    let res = arr_map([2, 4, 6], f);\n'
                '    println(res);\n'
                '    println(len(res));\n'
                '}\n',
                '[7, 13, 19]\n3\n',
            ),
            (
                emit_squam('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn main() {\n    println("a" * 2);\n}\n',
            'fn main() {\n    let bad = [1, "two"];\n    println(bad);\n}\n',
            'fn main() {\n    println(missing_sym);\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84005a.py', k], tests, ref)
