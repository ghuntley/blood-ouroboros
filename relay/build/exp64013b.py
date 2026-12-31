import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_gleam_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  io.print_char({ord(part)})')
        else:
            out.append(f'  io.print("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_gleam_prints(a) + [f'  io.print("{D}")'] + _encode_gleam_prints(b)
    t = Source('import gleam/io\npub fn main() {\n' + '\n'.join(body) + '\n}\n')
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
    'gleam64013': ['Gleam', 'Type-safe functional language with ADTs, case matching and pipes / Python'],
}

wrap = {'gleam64013': emit}

bad = [
    b'import gleam/io\npub fn main() { io.println(int.to_string(1 / 0)) }\n',
    b'pub fn not_main() { 1 }\n',
    b'import gleam/io\npub fn main() { io.print("unterminated) }\n',
]

_TESTS = [
    (
        'import gleam/io\n'
        'import gleam/int\n'
        'fn sum_list(xs: List(Int)) -> Int {\n'
        '  case xs {\n'
        '    [] -> 0\n'
        '    [h, ..t] -> h + sum_list(t)\n'
        '  }\n'
        '}\n'
        'pub fn main() {\n'
        '  [10, 20, 12] |> sum_list() |> int.to_string() |> io.println()\n'
        '}\n',
        '42\n',
    ),
    (
        'import gleam/io\n'
        'import gleam/int\n'
        'type Expr { Lit(Int) Add(Expr, Expr) }\n'
        'fn eval(e: Expr) -> Int {\n'
        '  case e {\n'
        '    Lit(n) -> n\n'
        '    Add(a, b) -> eval(a) + eval(b)\n'
        '  }\n'
        '}\n'
        'pub fn main() {\n'
        '  eval(Add(Lit(7), Lit(5))) |> int.to_string() |> io.println()\n'
        '}\n',
        '12\n',
    ),
    (
        'import gleam/io\n'
        'import gleam/int\n'
        'import gleam/list\n'
        'pub fn main() {\n'
        '  list.fold([1, 2, 3, 4], 1, fn(acc, x) { acc * x }) |> int.to_string() |> io.println()\n'
        '}\n',
        '24\n',
    ),
    (
        emit('GLEAM\n__INSERT_TABLE__\nBEAM\n').replace(D, 'OK'),
        'GLEAM\nOK\nBEAM\n',
    ),
]


def register(reg):
    reg(
        'gleam64013',
        'python',
        ['-B', '/tools/exp64013b.py', 'gleam64013'],
        _TESTS,
        'en.wikipedia.org/wiki/Gleam_(programming_language)',
    )
