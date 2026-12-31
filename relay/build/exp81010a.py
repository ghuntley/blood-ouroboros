D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii()
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_trompe(raw):
    left, right = raw.split(D)
    parts = [f'show("{_esc_dq(c)}")\n' for c in _chunk(left)]
    parts.append(f'show("{D}")\n')
    parts.extend(f'show("{_esc_dq(c)}")\n' for c in _chunk(right))
    return _make_source(raw, ''.join(parts), 'trompe81010')


def emit_ilo(raw):
    left, right = raw.split(D)
    parts = ['import std\n\ndef main: ptr argv, int argc -> int\n']
    for c in _chunk(left):
        parts.append(f'    "{_esc_dq(c)}" puts\n')
    parts.append(f'    "{D}" puts\n')
    for c in _chunk(right):
        parts.append(f'    "{_esc_dq(c)}" puts\n')
    parts.append('    0\n')
    return _make_source(raw, ''.join(parts), 'ilo81010')


def emit_kantan(raw):
    left, right = raw.split(D)
    parts = ['import "io"\n\ndef main(): void {\n']
    for c in _chunk(left):
        parts.append(f'    io.printf("%s", "{_esc_dq(c)}");\n')
    parts.append(f'    io.printf("%s", "{D}");\n')
    for c in _chunk(right):
        parts.append(f'    io.printf("%s", "{_esc_dq(c)}");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'kantan81010')


def emit_nytrix(raw):
    left, right = raw.split(D)
    parts = ['use core\n']
    for c in _chunk(left):
        parts.append(f'print("{_esc_dq(c)}")\n')
    parts.append(f'print("{D}")\n')
    for c in _chunk(right):
        parts.append(f'print("{_esc_dq(c)}")\n')
    return _make_source(raw, ''.join(parts), 'nytrix81010')


def emit_uzbeklang(raw):
    left, right = raw.split(D)
    parts = [f'chiqar "{_esc_dq(c)}";\n' for c in _chunk(left)]
    parts.append(f'chiqar "{D}";\n')
    parts.extend(f'chiqar "{_esc_dq(c)}";\n' for c in _chunk(right))
    return _make_source(raw, ''.join(parts), 'uzbeklang81010')


def emit_ironcamel(raw):
    left, right = raw.split(D)
    parts = ['fn main() {\n']
    for c in _chunk(left):
        parts.append(f'    write@stdout << "{_esc_dq(c)}";\n')
    parts.append(f'    write@stdout << "{D}";\n')
    for c in _chunk(right):
        parts.append(f'    write@stdout << "{_esc_dq(c)}";\n')
    parts.append('    0\n}\n')
    return _make_source(raw, ''.join(parts), 'ironcamel81010')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '@'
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


wrap = {
    'trompe81010': emit_trompe,
    'ilo81010': emit_ilo,
    'kantan81010': emit_kantan,
    'nytrix81010': emit_nytrix,
    'uzbeklang81010': emit_uzbeklang,
    'ironcamel81010': emit_ironcamel,
}

SPECS = {
    'trompe81010': (
        'trompe',
        'Strongly-typed scripting language with def/end, let, if/then/else, for..in..do, case..when and show / CPython WASI',
        'https://github.com/szktty/trompe',
        [
            (
                '-- factorial via recursion and if/else\n'
                'def fact(n)\n'
                '  if n == 0 then 1 else n * fact(n - 1) end\n'
                'end\n'
                'show(fact(5))\n',
                '120',
            ),
            (
                'for i in 1..4 do\n'
                '  let tag = case i do\n'
                '    when 1 then "one"\n'
                '    when 2 then "two"\n'
                '    when _ then "many"\n'
                '  end\n'
                '  show(tag)\n'
                '  show(":")\n'
                'end\n',
                'one:two:many:many:',
            ),
            (
                'let xs = [10, 20, 30]\n'
                'show(xs[1] + 7)\n',
                '27',
            ),
            (
                emit_trompe('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'if 1 then show(1)\n',
            'show("unterminated)\n',
            'show(missing_var)\n',
        ],
    ),
    'ilo81010': (
        'ilo',
        'Whitespace-indented stack-oriented language with import std, def..->.. RPN bodies, if/else and puts / CPython WASI',
        'https://github.com/nootr/ilo',
        [
            (
                'import std\n\n'
                'def add: int x, int y -> int\n'
                '    x y +\n\n'
                'def main: ptr argv, int argc -> int\n'
                '    2 1 add 4 < if\n'
                '        "Yeah\\n" puts\n'
                '    else\n'
                '        "Huh?!\\n" puts\n'
                '    0\n',
                'Yeah\n',
            ),
            (
                'import std\n\n'
                'def sq: int n -> int\n'
                '    n dup *\n\n'
                'def main: -> int\n'
                '    6 sq puti\n'
                '    "!" puts\n'
                '    0\n',
                '36!',
            ),
            (
                'def main: -> int\n'
                '    10 3 - 5 > if\n'
                '        "gt" puts\n'
                '    else\n'
                '        "le" puts\n'
                '    0\n',
                'gt',
            ),
            (
                emit_ilo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'def bad: int x -> int\n    x +\n',
            'def main: -> int\n    puts\n',
            'not_a_def\n',
        ],
    ),
    'kantan81010': (
        'kantan',
        'C-like systems language with import "io", type struct, def, let, &/* pointers and io.printf / CPython WASI',
        'https://github.com/Funkschy/kantan',
        [
            (
                'import "io"\n\n'
                'def main(): void {\n'
                '    let i = 42;\n'
                '    let ptr = &i;\n'
                '    let a = *ptr + 5;\n'
                '    io.printf("%d", a);\n'
                '}\n',
                '47',
            ),
            (
                'import "io"\n\n'
                'type Address struct {\n'
                '    city: string,\n'
                '    hnr: string\n'
                '}\n'
                'type Person struct {\n'
                '    name: string,\n'
                '    age: i32,\n'
                '    address: Address\n'
                '}\n'
                'def make_person(name: string, city: string, age: i32): Person {\n'
                '    return Person { name: name, age: age, address: Address { city: city, hnr: "100" } };\n'
                '}\n'
                'def main(): void {\n'
                '    let fmt = "%s:%s:%s|";\n'
                '    let p = make_person("Peter", "Berlin", 20);\n'
                '    let hans = p;\n'
                '    hans.address.city = "Neuss";\n'
                '    hans.name = "Hans";\n'
                '    io.printf(fmt, p.name, p.address.city, p.address.hnr);\n'
                '    io.printf(fmt, hans.name, hans.address.city, hans.address.hnr);\n'
                '}\n',
                'Peter:Berlin:100|Hans:Neuss:100|',
            ),
            (
                'import "io"\n\n'
                'def fib(n: i32): i32 {\n'
                '    if (n <= 1) { return n; }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'def main(): void {\n'
                '    io.printf("fib=%d", fib(7));\n'
                '}\n',
                'fib=13',
            ),
            (
                emit_kantan('100% "a"\\b\n__INSERT_TABLE__').replace(D, '%Z%'),
                '100% "a"\\b\n%Z%',
            ),
        ],
        [
            'def main(): void { io.printf("no_import"); }\n',
            'import "io"\ndef helper(): void {}\n',
            'import "io"\ndef main(): void { let x = ; }\n',
        ],
    ),
    'nytrix81010': (
        'nytrix',
        'Statically typed systems language with use core, enum/match, fn, comptime, assert and range.map / CPython WASI',
        'https://github.com/nytrix-lang/nytrix',
        [
            (
                'use core\n'
                'fn greet(str name) str {\n'
                '    "Hello, " + name + "!"\n'
                '}\n'
                'print(greet("Nytrix"))\n',
                'Hello, Nytrix!',
            ),
            (
                'use core\n'
                'enum Shape {\n'
                '    Square(int side),\n'
                '    Rectangle(int width, int height),\n'
                '    Empty\n'
                '}\n'
                'fn area(Shape shape) int {\n'
                '    match shape {\n'
                '        Shape.Square(s) -> s * s\n'
                '        Shape.Rectangle(w, h) -> w * h\n'
                '        Shape.Empty -> 0\n'
                '    }\n'
                '}\n'
                'assert(area(Shape.Square(4)) == 16, "area")\n'
                'print(str(area(Shape.Rectangle(3, 5))))\n',
                '15',
            ),
            (
                'print(comptime{\n'
                '    str(range(4).map(fn(i){ i + 2**5 }))\n'
                '})\n',
                '[32, 33, 34, 35]',
            ),
            (
                emit_nytrix('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'assert(1 == 2, "fail")\n',
            'fn broken(x { print(x) }\n',
            'print(unknown_ident)\n',
        ],
    ),
    'uzbeklang81010': (
        'UzbekLang',
        'Uzbek-keyword programming language with ozgaruvchi, chiqar, f(..|..), qaytar, agar/yoki and t/nt / CPython WASI',
        'https://github.com/umaarov/UzbekLang',
        [
            (
                'ozgaruvchi a -> 5;\n'
                'ozgaruvchi b -> 21;\n'
                'chiqar a + b;\n',
                '26',
            ),
            (
                'f funktsiya(a | b) {\n'
                '  qaytar a + b;\n'
                '}\n'
                'ozgaruvchi qoshish -> funktsiya(5 | 7);\n'
                'chiqar qoshish;\n',
                '12',
            ),
            (
                'agar (10 == 15) {\n'
                '  chiqar t;\n'
                '} yoki {\n'
                '  chiqar nt;\n'
                '}\n',
                'nt',
            ),
            (
                emit_uzbeklang('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'ozgaruvchi x -> 5\n',
            'chiqar missing_var;\n',
            'agar (1 == 1) { chiqar 1; \n',
        ],
    ),
    'ironcamel81010': (
        'ironCamel',
        'Pure functional imperative language with fn, let, if/then/else, closures, prefix ops and IO wormholes / CPython WASI',
        'https://github.com/Endle/ironCamel',
        [
            (
                'fn fac(n) {\n'
                '    if <=(n, 1) then { 1 } else { *(n, fac(-(n, 1))) }\n'
                '}\n'
                'fn main() {\n'
                '    let r = fac(6);\n'
                '    writeline@stdout << r;\n'
                '    0\n'
                '}\n',
                '720\n',
            ),
            (
                'fn main() {\n'
                '    let add = |x, y| { +(x, y) };\n'
                '    let xs = cons(10, list(20, 30));\n'
                '    write@stdout << add(hd(xs), hd(tl(xs)));\n'
                '    0\n'
                '}\n',
                '30',
            ),
            (
                'fn main() {\n'
                '    let s = if ==(atoi("42"), 42) then { "ok" } else { "no" };\n'
                '    write@stdout << s;\n'
                '    0\n'
                '}\n',
                'ok',
            ),
            (
                emit_ironcamel('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'fn main() { let x = 01; 0 }\n',
            'fn main() { let x = 1; let x = 2; 0 }\n',
            'fn main() { missing }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81010.py', k], tests, ref)
