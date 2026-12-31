import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_seed7_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'    write(chr({ord(part)}));')
        else:
            out.append(f'    write("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_seed7_writes(a) + [f'    write("{D}");'] + _encode_seed7_writes(b)
    t = Source('$ include "seed7_05.s7i";\nconst proc: main is func\n  begin\n' + '\n'.join(body) + '\n  end func;\n')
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
    'seed764013': ['Seed7', 'Extensible statically typed language (Thomas Mertes) / QuickJS'],
}

wrap = {'seed764013': emit}

bad = [
    b'$ include "seed7_05.s7i";\nconst proc: main is func begin writeln(1 / 0); end func;\n',
    b'const proc: not_main is func begin writeln("hi"); end func;\n',
    b'const proc: main is func begin writeln("unclosed); end func;\n',
]

_TESTS = [
    (
        '$ include "seed7_05.s7i";\n'
        'const func integer: fact (in integer: n) is func\n'
        '  result\n'
        '    var integer: res is 1;\n'
        '  begin\n'
        '    if n > 1 then\n'
        '      res := n * fact(n - 1);\n'
        '    end if;\n'
        '  end func;\n'
        'const proc: main is func\n'
        '  begin\n'
        '    writeln(fact(6));\n'
        '  end func;\n',
        '720\n',
    ),
    (
        '$ include "seed7_05.s7i";\n'
        'const proc: main is func\n'
        '  local\n'
        '    var integer: i is 0;\n'
        '    var integer: sum is 0;\n'
        '  begin\n'
        '    for i range 1 to 5 do\n'
        '      sum := sum + i * i;\n'
        '    end for;\n'
        '    writeln(sum);\n'
        '  end func;\n',
        '55\n',
    ),
    (
        '$ include "seed7_05.s7i";\n'
        'const proc: main is func\n'
        '  local\n'
        '    var integer: x is 3;\n'
        '  begin\n'
        '    if x = 1 then write("ONE");\n'
        '    elsif x = 3 then write("THREE");\n'
        '    else write("OTHER");\n'
        '    end if;\n'
        '  end func;\n',
        'THREE',
    ),
    (
        emit('S7\n__INSERT_TABLE__\nEND\n').replace(D, 'OK'),
        'S7\nOK\nEND\n',
    ),
]


def register(reg):
    reg(
        'seed764013',
        'qjs',
        ['--std', '--script', '/tools/exp64013c_seed764013.js'],
        _TESTS,
        'en.wikipedia.org/wiki/Seed7',
    )
