import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_redscript_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  PutChar({ord(part)});')
        else:
            out.append(f'  PrintRaw("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_redscript_prints(a) + [f'  PrintRaw("{D}");'] + _encode_redscript_prints(b)
    t = Source('public func Main() -> Void {\n' + '\n'.join(body) + '\n}\n')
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
    'redscript69003': ['Redscript', 'Statically-typed OOP scripting language (.reds) with classes, generics and -> return types / QuickJS'],
}

wrap = {'redscript69003': emit}

bad = [
    'public func NotMain() -> Void { Log("hi"); }\n',
    'public func Main() -> Void { Log(missing_reds_var); }\n',
    'public func Main() -> Void { Log("unclosed); }\n',
]

_TESTS = [
    (
        'public class Accum {\n'
        '  public let sum: Int32;\n'
        '  public func Add(v: Int32) -> Int32 {\n'
        '    this.sum += v;\n'
        '    return this.sum;\n'
        '  }\n'
        '}\n'
        'public func Main() -> Void {\n'
        '  let a: Accum = new Accum();\n'
        '  a.sum = 10;\n'
        '  for x in [1, 2, 3, 4] {\n'
        '    a.Add(x * 2);\n'
        '  }\n'
        '  Log(ToString(a.sum));\n'
        '}\n',
        '30\n',
    ),
    (
        'func Fact(n: Int32) -> Int32 {\n'
        '  if n <= 1 { return 1; }\n'
        '  return n * Fact(n - 1);\n'
        '}\n'
        'public func Main() -> Void {\n'
        '  Log("5!=" + ToString(Fact(5)));\n'
        '}\n',
        '5!=120\n',
    ),
    (
        'public func Main() -> Void {\n'
        '  let xs: array<Int32> = [3, 6];\n'
        '  ArrayPush(xs, 9);\n'
        '  Log(ToString(ArraySize(xs)) + ":" + ToString(xs[2]));\n'
        '}\n',
        '3:9\n',
    ),
]


def register(reg):
    reg(
        'redscript69003',
        'qjs',
        ['--std', '--script', '/tools/exp69003c_redscript69003.js'],
        _TESTS,
        'https://github.com/jac3km4/redscript',
    )
