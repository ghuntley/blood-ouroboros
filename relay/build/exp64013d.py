import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_ec_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'      putchar({ord(part)});')
        else:
            out.append(f'      Print("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_ec_prints(a) + [f'      Print("{D}");'] + _encode_ec_prints(b)
    t = Source('class App : Application\n{\n   void Main()\n   {\n' + '\n'.join(body) + '\n   }\n}\n')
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
    'ec64013': ['eC', 'Ecere C OOP language (classes, properties, Application::Main) / Python'],
}

wrap = {'ec64013': emit}

bad = [
    b'class App : Application { void Main() { PrintLn(1 / 0); } }\n',
    b'class NoMain { int x = 1; }\n',
    b'class App : Application { void Main() { Print("unclosed); } }\n',
]

_TESTS = [
    (
        'class Box\n'
        '{\n'
        '   int raw = 0;\n'
        '   property int doubled\n'
        '   {\n'
        '      get { return raw * 2; }\n'
        '      set { raw = value; }\n'
        '   }\n'
        '}\n'
        'class HelloApp : Application\n'
        '{\n'
        '   void Main()\n'
        '   {\n'
        '      Box b = new Box { doubled = 21 };\n'
        '      PrintLn(b.doubled);\n'
        '   }\n'
        '}\n',
        '42\n',
    ),
    (
        'class Base { int x = 10; int val() { return x; } }\n'
        'class Sub : Base { int y = 5; int val() { return x + y; } }\n'
        'class App : Application\n'
        '{\n'
        '   void Main()\n'
        '   {\n'
        '      Sub s = new Sub { x = 12, y = 8 };\n'
        '      PrintLn(s.val());\n'
        '   }\n'
        '}\n',
        '20\n',
    ),
    (
        'class App : Application\n'
        '{\n'
        '   void Main()\n'
        '   {\n'
        '      int sum = 0;\n'
        '      for(int i = 1; i <= 5; i++) sum += i;\n'
        '      PrintLn(sum);\n'
        '   }\n'
        '}\n',
        '15\n',
    ),
    (
        emit('EC\n__INSERT_TABLE__\nECERE\n').replace(D, 'OOP'),
        'EC\nOOP\nECERE\n',
    ),
]


def register(reg):
    reg(
        'ec64013',
        'python',
        ['-B', '/tools/exp64013d.py', 'ec64013'],
        _TESTS,
        'ecere.org',
    )
