import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_mac1_lines(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  LOCO {ord(part)}\n  STOD 4094')
        else:
            out.append(f'  .TEXT "{part}"')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _encode_mac1_lines(a) + [f'  .TEXT "{D}"'] + _encode_mac1_lines(b) + ['  HALT']
    t = Source('\n'.join(lines) + '\n')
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
    'mac162025': ['Mac-1', 'Tanenbaum Structured Computer Organization 16-bit accumulator ISA / QuickJS'],
}

wrap = {'mac162025': emit}

bad = [
    b'  JUMP MISSING\n  HALT\n',
    b'  BAD_OPCODE 10\n',
    b'  .TEXT "unclosed\n',
]

_TESTS = [
    (
        '/ Multiply 6 * 7 by repeated addition\n'
        '  .DATA A 6\n'
        '  .DATA B 7\n'
        '  .DATA RES 0\n'
        'LOOP: LODD B\n'
        '  JZER DONE\n'
        '  SUBD ONE\n'
        '  STOD B\n'
        '  LODD RES\n'
        '  ADDD A\n'
        '  STOD RES\n'
        '  JUMP LOOP\n'
        'DONE: LODD RES\n'
        '  STOD 4095\n'
        '  HALT\n'
        '  .DATA ONE 1\n',
        '42\n',
    ),
    (
        '/ Subroutine sum(1..5) via CALL/RETN and stack\n'
        '  LOCO 5\n'
        '  PUSH\n'
        '  CALL SUMN\n'
        '  INSP 1\n'
        '  STOD 4095\n'
        '  HALT\n'
        'SUMN: LODL 1\n'
        '  JZER BASE\n'
        '  SUBD C1\n'
        '  PUSH\n'
        '  CALL SUMN\n'
        '  INSP 1\n'
        '  ADDL 1\n'
        '  RETN\n'
        'BASE: LOCO 0\n'
        '  RETN\n'
        '  .DATA C1 1\n',
        '15\n',
    ),
    (
        '  LOCO 65\n'
        '  STOD 4094\n'
        '  LOCO 66\n'
        '  STOD 4094\n'
        '  LOCO 10\n'
        '  STOD 4094\n'
        '  HALT\n',
        'AB\n',
    ),
    (
        emit('MAC1\n__INSERT_TABLE__\nMIC1\n').replace(D, 'OK'),
        'MAC1\nOK\nMIC1\n',
    ),
]


def register(reg):
    reg(
        'mac162025',
        'qjs',
        ['--std', '--script', '/tools/exp62025e_mac162025.js'],
        _TESTS,
        'foldoc.org/Mac-1',
    )
