import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_karl_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  write(chr({ord(part)}));')
        else:
            out.append(f'  write("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    stmts = _encode_karl_writes(a) + [f'  write("{D}");'] + _encode_karl_writes(b)
    t = Source('task main begin\n' + '\n'.join(stmts) + '\nend\n')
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
    'karl61023': [
        'Knowledge Acquisition and Representation Language',
        'KARL F-logic domain rules and Dynamic Logic task layer (Fensel 1993) / QuickJS',
    ],
}

wrap = {'karl61023': emit}

bad = [
    b'task main begin write(1 / 0); end\n',
    b'task main begin write(missing_var); end\n',
    b'task main begin while true do write("x") end\n',
]

_TESTS = [
    (
        'manager :: employee.\n'
        'alice : manager.\n'
        'bob : employee.\n'
        'alice[salary -> 2000].\n'
        'bob[salary -> 900].\n'
        'X[bonus -> true] :- X : employee, X[salary -> S], S > 1000.\n'
        'task main begin\n'
        '  for W where W[bonus -> true] do\n'
        '    writeln(W);\n'
        '  od;\n'
        'end\n',
        'alice\n',
    ),
    (
        'item1[price -> 120].\n'
        'item1[tax -> T] :- item1[price -> P], T is P / 10.\n'
        'task main begin\n'
        '  for T where item1[tax -> T] do\n'
        '    writeln(T);\n'
        '  od;\n'
        'end\n',
        '12\n',
    ),
    (
        'task main begin\n'
        '  var i := 1;\n'
        '  var acc := 1;\n'
        '  while i <= 5 do\n'
        '    acc := acc * i;\n'
        '    i := i + 1;\n'
        '  od;\n'
        '  writeln(acc);\n'
        'end\n',
        '120\n',
    ),
    (
        emit('KARL\n__INSERT_TABLE__\nEND\n').replace(D, 'L-P'),
        'KARL\nL-P\nEND\n',
    ),
]


def register(reg):
    reg(
        'karl61023',
        'qjs',
        ['--std', '--script', '/tools/exp61023g_karl61023.js'],
        _TESTS,
        'pldb.io/concepts/karl.html',
    )
