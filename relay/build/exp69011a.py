"""Ouroboros module for Wave 690 Lane 11 (JudoScript)."""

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


def _make_source(raw: str, text: str, k: str) -> Source:
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_judoscript(raw: str) -> Source:
    left, right = raw.split(D)
    args = ['"' + _esc_dq(ch) + '"' for ch in _chunk(left)]
    args.append('"' + D + '"')
    args.extend('"' + _esc_dq(ch) + '"' for ch in _chunk(right))
    return _make_source(raw, 'print ' + ', '.join(args) + ';\n', 'judoscript69011')


def js_wrap(t: str) -> str:
    assert t.count(D) == 1
    left, right = t.split(D)
    return (
        f'const a = {json.dumps(left)};\n'
        f'const d = {json.dumps(D)};\n'
        f'const b = {json.dumps(right)};\n'
        'std.out.puts(a + d + b);\n'
        'std.out.flush();\n'
    )


def py_wrap(t: str) -> str:
    assert t.count(D) == 1
    left, right = t.split(D)
    return (
        'import sys\n'
        f'a = {left!r}\n'
        f'd = {D!r}\n'
        f'b = {right!r}\n'
        'sys.stdout.buffer.write((a + d + b).encode("ascii"))\n'
    )


labels = {
    'judoscript69011': [
        'JudoScript',
        'James Jianbo Huang 2001 scripting language (print/println/@ concat/function/for from..to/structs) / CPython WASI',
    ],
}

wrap = {
    'judoscript69011': emit_judoscript,
}

refs = {
    'judoscript69011': 'https://en.wikipedia.org/wiki/Judoscript',
}

bad = {
    'judoscript69011': [
        'println "unterminated;',
        'println unknown_var;',
        'for x from 1 { println x; }',
    ],
}

_TESTS = {
    'judoscript69011': [
        (
            '// recursive function + string concatenation @\n'
            'function fact n {\n'
            '  if n <= 1 { return 1; }\n'
            '  return n * fact(n - 1);\n'
            '}\n'
            'println "5!=" @ fact(5);\n',
            '5!=120\n',
        ),
        (
            '/* loops, arrays, structs, switch */\n'
            'arr = [10, 20, 30];\n'
            'rec = { name: "judo", ver: 1 };\n'
            'sum = 0;\n'
            'for x in arr { sum += x; }\n'
            'for i from 1 to 3 { sum += i; }\n'
            'print rec.name.toUpper(), ":", sum;\n',
            'JUDO:66',
        ),
        (
            'x = 2;\n'
            'switch x {\n'
            '  case 1: print "one"; break;\n'
            '  case 2: print "two"; break;\n'
            '  default: print "other";\n'
            '}\n'
            'println "::", [[multi\nline]];\n',
            'two::multi\nline\n',
        ),
        (
            emit_judoscript('A\n"B"\\C\t__INSERT_TABLE__\nZ').replace(D, 'OK'),
            'A\n"B"\\C\tOK\nZ',
        ),
    ],
}


def register(reg):
    for k in ('judoscript69011',):
        reg(k, 'python', ['-B', '/tools/exp69011a.py', k], _TESTS[k], refs[k])
