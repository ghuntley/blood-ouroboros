import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_concrete_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'    putchar({ord(part)});')
        else:
            out.append(f'    print("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_concrete_prints(a) + [f'    print("{D}");'] + _encode_concrete_prints(b)
    t = Source('pub fn main() with(Std) -> Int {\n' + '\n'.join(body) + '\n    return 0;\n}\n')
    t.raw = raw
    return t


def _split_for_wrap(t):
    assert t.count(D) == 1
    a, b = t.split(D)
    i = 0
    while f'@@T{i}@@' in a or f'@@T{i}@@' in b:
        i += 1
    tag = f'@@T{i}@@'
    return tag, json.dumps(a + tag + b, ensure_ascii=True)


def js_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'std.out.puts({lit}.split({json.dumps(tag)}).join("{D}"));\n'


def py_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'print({lit}.replace({json.dumps(tag)}, "{D}"), end="")\n'


labels = {
    'concrete64013': ['Concrete', 'Memory-safe systems language with explicit capabilities, structs and linear-style syntax / Python'],
}

wrap = {'concrete64013': emit}

bad = [
    b'fn not_main() -> Int { return 1; }\n',
    b'pub fn main() -> Int { println(undeclared_var); return 0; }\n',
    b'pub fn main() -> Int { let x: Int = "unterminated; return 0; }\n',
]

_TESTS = [
    (
        'pub fn main() with(Std) -> Int {\n'
        '    println("Hello, Concrete!");\n'
        '    return 0;\n'
        '}\n',
        'Hello, Concrete!\n',
    ),
    (
        'struct Point { x: Int, y: Int }\n'
        'fn dot(a: Point, b: Point) -> Int {\n'
        '    return a.x * b.x + a.y * b.y;\n'
        '}\n'
        'pub fn main() with(Std) -> Int {\n'
        '    let p: Point = Point { x: 3, y: 4 };\n'
        '    let q: Point = Point { x: 5, y: 6 };\n'
        '    println(dot(p, q));\n'
        '    return 0;\n'
        '}\n',
        '39\n',
    ),
    (
        'fn fib(n: Int) -> Int {\n'
        '    if n <= 1 { return n; }\n'
        '    return fib(n - 1) + fib(n - 2);\n'
        '}\n'
        'pub fn main() -> Int {\n'
        '    let mut s: Int = 0;\n'
        '    for (let mut i: Int = 1; i <= 6; i = i + 1) {\n'
        '        s = s + fib(i);\n'
        '    }\n'
        '    println("fibsum=" + s);\n'
        '    return 0;\n'
        '}\n',
        'fibsum=20\n',
    ),
]


def register(reg):
    reg(
        'concrete64013',
        'python',
        ['-B', '/tools/exp64013h.py', 'concrete64013'],
        _TESTS,
        'https://github.com/lambdaclass/concrete',
    )
