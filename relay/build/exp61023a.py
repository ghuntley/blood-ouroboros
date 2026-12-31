import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_d4_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  Write(Chr({ord(part)}));')
        else:
            out.append(f'  Write("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    stmts = _encode_d4_writes(a) + [f'  Write("{D}");'] + _encode_d4_writes(b)
    t = Source('begin\n' + '\n'.join(stmts) + '\nend;\n')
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
    'd461023': ['D4', 'Dataphor relational and imperative language (Third Manifesto) / QuickJS'],
}

wrap = {'d461023': emit}

bad = [
    b'begin Write(1 / 0); end;\n',
    b'begin var x := table { row { A 1 } }; Write(x.B); end;\n',
    b'begin if true then Write("x")',
]

_TESTS = [
    (
        'begin\n'
        '  var T := table { row { ID 1, Name "Ada", Score 95 }, row { ID 2, Name "Bob", Score 70 }, row { ID 3, Name "Cy", Score 88 } };\n'
        '  var Q := T where Score >= 80 select { ID, Name };\n'
        '  for R in Q do\n'
        '    WriteLine(R.Name);\n'
        'end;\n',
        'Ada\nCy\n',
    ),
    (
        'create operator Fact(N : Integer) : Integer\n'
        'begin\n'
        '  if N < 2 then result := 1 else result := N * Fact(N - 1);\n'
        'end;\n'
        'begin\n'
        '  WriteLine(Fact(6));\n'
        'end;\n',
        '720\n',
    ),
    (
        'begin\n'
        '  var A := table { row { K 1, V "X" }, row { K 2, V "Y" } };\n'
        '  var B := table { row { K 2, W 99 } };\n'
        '  var J := A join B;\n'
        '  WriteLine(Count(J));\n'
        'end;\n',
        '1\n',
    ),
    (
        emit('D4\n__INSERT_TABLE__\nREL\n').replace(D, 'OK'),
        'D4\nOK\nREL\n',
    ),
]


def register(reg):
    reg(
        'd461023',
        'qjs',
        ['--std', '--script', '/tools/exp61023a_d461023.js'],
        _TESTS,
        'en.wikipedia.org/wiki/D4_(programming_language)',
    )
