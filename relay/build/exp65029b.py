import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_jass_calls(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'    call WriteChar({ord(part)})')
        else:
            out.append(f'    call WriteRaw("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_jass_calls(a) + [f'    call WriteRaw("{D}")'] + _encode_jass_calls(b)
    t = Source('function main takes nothing returns nothing\n' + '\n'.join(body) + '\nendfunction\n')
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
    'jass65029': ['JASS', 'Warcraft III event-driven procedural scripting language (globals, takes/returns, loop/exitwhen) / Python'],
}

wrap = {'jass65029': emit}

bad = [
    b'function not_main takes nothing returns nothing\n  call BJDebugMsg("x")\nendfunction\n',
    b'function main takes nothing returns nothing\n  call BJDebugMsg(undeclared_jass)\nendfunction\n',
    b'function main takes nothing returns nothing\n  call BJDebugMsg("unclosed)\nendfunction\n',
]

_TESTS = [
    (
        'function main takes nothing returns nothing\n'
        '    call BJDebugMsg("Hello, JASS!")\n'
        'endfunction\n',
        'Hello, JASS!\n',
    ),
    (
        'globals\n'
        '    integer array scores\n'
        'endglobals\n'
        'function fact takes integer n returns integer\n'
        '    if n <= 1 then\n'
        '        return 1\n'
        '    endif\n'
        '    return n * fact(n - 1)\n'
        'endfunction\n'
        'function main takes nothing returns nothing\n'
        '    local integer i = 1\n'
        '    local integer sum = 0\n'
        '    set scores[0] = fact(5)\n'
        '    loop\n'
        '        exitwhen i > 4\n'
        '        set sum = sum + i\n'
        '        set i = i + 1\n'
        '    endloop\n'
        '    call BJDebugMsg(I2S(scores[0]) + ":" + I2S(sum))\n'
        'endfunction\n',
        '120:10\n',
    ),
    (
        'function classify takes integer n returns string\n'
        '    if n < 0 then\n'
        '        return "neg"\n'
        '    elseif n == 0 then\n'
        '        return "zero"\n'
        '    else\n'
        '        return "pos"\n'
        '    endif\n'
        'endfunction\n'
        'function main takes nothing returns nothing\n'
        '    call BJDebugMsg(classify(-2) + "," + classify(0) + "," + classify(7))\n'
        'endfunction\n',
        'neg,zero,pos\n',
    ),
]


def register(reg):
    reg(
        'jass65029',
        'python',
        ['-B', '/tools/exp65029b.py', 'jass65029'],
        _TESTS,
        'https://en.wikipedia.org/wiki/JASS_(scripting_language)',
    )
