"""Module contract for exp800 lane 09: OutputF."""
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s: str) -> str:
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s: str, size: int = 65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit_outputf(raw: str) -> Source:
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('Output "' + _esc_dq(ch) + '"\n')
    parts.append('Output "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('Output "' + _esc_dq(ch) + '"\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = 'outputf80009'
    return res


def js_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP80009@@'
    while tag in t:
        tag += '@'
    res = f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join('{D}'));\n"
    assert res.count(D) == 1 and res.isascii()
    return res


def py_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP80009@@'
    while tag in t:
        tag += '@'
    res = f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, '{D}'), end='')\n"
    assert res.count(D) == 1 and res.isascii()
    return res


wrap = {
    'outputf80009': emit_outputf,
}

labels = {
    'outputf80009': [
        'OutputF',
        'Superset of Output with Fuck <value> Brainfuck execution / CPython WASI',
    ],
}

tests = {
    'outputf80009': [
        (
            'Fuck "++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++."\n',
            'Hello World!\n',
        ),
        (
            'Output "6*7="\n'
            'Fuck "++++++[>++++++++<-]>++++.--."\n',
            '6*7=42',
        ),
        (
            'Fuck the source code\n'
            '++++++[>++++++++++<-]>+++++.\n'
            'Output "K"\n',
            'AK',
        ),
        (
            emit_outputf('a"b\\c\td\n__INSERT_TABLE__').replace(D, 'Z'),
            'a"b\\c\td\nZ',
        ),
    ],
}

bad = {
    'outputf80009': [
        'Fuck "[\n',
        'Fuck "["\n',
        'UnknownCommand "hi"\n',
        'Output the input\n',
    ],
}


def register(reg):
    reg(
        'outputf80009',
        'python',
        ['-B', '/tools/exp80009a.py', 'outputf80009'],
        tests['outputf80009'],
        'esolangs.org/wiki/OutputF',
    )
