import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_haxe_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'    Sys.print(String.fromCharCode({ord(part)}));')
        else:
            out.append(f'    Sys.print("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_haxe_prints(a) + [f'    Sys.print("{D}");'] + _encode_haxe_prints(b)
    t = Source('class Main {\n  static public function main():Void {\n' + '\n'.join(body) + '\n  }\n}\n')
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
    'haxe64013': ['Haxe', 'Statically-typed OOP/functional cross-platform language / QuickJS'],
}

wrap = {'haxe64013': emit}

bad = [
    b'class Main { static public function main():Void { Sys.print(1 / 0); } }\n',
    b'class Other { static public function main():Void {} }\n',
    b'class Main { static public function main():Void { Sys.print("unclosed); } }\n',
]

_TESTS = [
    (
        'class Counter {\n'
        '  var n:Int;\n'
        '  public function new(start:Int) { this.n = start; }\n'
        '  public function add(k:Int):Int { this.n += k; return this.n; }\n'
        '}\n'
        'class Main {\n'
        '  static public function main():Void {\n'
        '    var c = new Counter(10);\n'
        '    for (i in 1...5) { c.add(i); }\n'
        '    Sys.println(c.add(0));\n'
        '  }\n'
        '}\n',
        '20\n',
    ),
    (
        'class Main {\n'
        '  static function fib(n:Int):Int {\n'
        '    if (n < 2) return n; else return fib(n - 1) + fib(n - 2);\n'
        '  }\n'
        '  static public function main():Void {\n'
        '    Sys.println(fib(8));\n'
        '  }\n'
        '}\n',
        '21\n',
    ),
    (
        'class Main {\n'
        '  static public function main():Void {\n'
        '    var x = 2;\n'
        '    switch (x) {\n'
        '      case 1: Sys.print("ONE");\n'
        '      case 2: Sys.print("TWO");\n'
        '      default: Sys.print("OTHER");\n'
        '    }\n'
        '  }\n'
        '}\n',
        'TWO',
    ),
    (
        emit('HAXE\n__INSERT_TABLE__\nHX\n').replace(D, 'OK'),
        'HAXE\nOK\nHX\n',
    ),
]


def register(reg):
    reg(
        'haxe64013',
        'qjs',
        ['--std', '--script', '/tools/exp64013a_haxe64013.js'],
        _TESTS,
        'haxe.org',
    )
