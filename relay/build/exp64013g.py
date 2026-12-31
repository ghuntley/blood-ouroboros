import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_buzz_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  std\\write(std\\chr({ord(part)}));')
        else:
            out.append(f'  std\\write("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_buzz_writes(a) + [f'  std\\write("{D}");'] + _encode_buzz_writes(b)
    t = Source('import "std";\n\nfun main(_: [str]) > void {\n' + '\n'.join(body) + '\n}\n')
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
    'buzz64013': ['buzz', 'Statically-typed scripting language with objects, fiber-style functions and std\\ namespaces / QuickJS'],
}

wrap = {'buzz64013': emit}

bad = [
    b'fun broken( { return 1; }\n',
    b'import "std";\nstd\\print(undeclared_buzz_name);\n',
    b'fun main(_: [str]) > void { var x: int = "unclosed; }\n',
]

_TESTS = [
    (
        'import "std";\n'
        'fun fact(n: int) > int {\n'
        '  if (n <= 1) { return 1; }\n'
        '  return n * fact(n - 1);\n'
        '}\n'
        'fun main(_: [str]) > void {\n'
        '  std\\print("fact(6)=" + std\\toStr(fact(6)));\n'
        '}\n',
        'fact(6)=720\n',
    ),
    (
        'import "std";\n'
        'object Vec2 { x: int = 0, y: int = 0 }\n'
        'fun main(_: [str]) > void {\n'
        '  final p: Vec2 = Vec2{ x = 3, y = 4 };\n'
        '  var sum: int = 0;\n'
        '  foreach (var v in [p.x, p.y, 5]) {\n'
        '    sum = sum + v;\n'
        '  }\n'
        '  std\\print(sum);\n'
        '}\n',
        '12\n',
    ),
    (
        'import "std";\n'
        'fun main(_: [str]) > void {\n'
        '  var out: str = "";\n'
        '  for (var i: int = 0; i < 4; i = i + 1) {\n'
        '    out = out + std\\toStr(i * i);\n'
        '    if (i < 3) { out = out + ","; }\n'
        '  }\n'
        '  std\\write(out);\n'
        '  std\\write(std\\chr(10));\n'
        '}\n',
        '0,1,4,9\n',
    ),
]


def register(reg):
    reg(
        'buzz64013',
        'qjs',
        ['--std', '--script', '/tools/exp64013g_buzz64013.js'],
        _TESTS,
        'https://github.com/buzz-language/buzz',
    )
