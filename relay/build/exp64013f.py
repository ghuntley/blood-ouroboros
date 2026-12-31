import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_rk_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  putchar: {ord(part)}')
        else:
            out.append(f'  print: "{part}"')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_rk_prints(a) + [f'  print: "{D}"'] + _encode_rk_prints(b)
    t = Source('rk:start\n' + '\n'.join(body) + '\nrk:end\n')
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
    'rk64013': ['rk', 'Imperative block-structured language with rk:start/rk:end delimiters, subs and loops / Python'],
}

wrap = {'rk64013': emit}

bad = [
    b'print: "missing rk:start"\n',
    b'rk:start\n  print: "unterminated\nrk:end\n',
    b'rk:start\n  print: undeclared_var\nrk:end\n',
]

_TESTS = [
    (
        b'rk:start\n'
        b'  print: "Hello, World!"\n'
        b'rk:end\n',
        b'Hello, World!',
    ),
    (
        b'rk:start\n'
        b'  sub fact(n)\n'
        b'    if n <= 1 then\n'
        b'      return 1\n'
        b'    else\n'
        b'      return n * fact(n - 1)\n'
        b'    end\n'
        b'  end\n'
        b'  var acc = 0\n'
        b'  for i = 1 to 5 do\n'
        b'    acc = acc + i\n'
        b'  end\n'
        b'  println: fact(5)\n'
        b'  println: acc\n'
        b'rk:end\n',
        b'120\n15\n',
    ),
    (
        b'rk:start\n'
        b'  var x = 1\n'
        b'  var p = 1\n'
        b'  while x <= 4 do\n'
        b'    p = p * x\n'
        b'    x = x + 1\n'
        b'  end\n'
        b'  println: "prod=" + p\n'
        b'rk:end\n',
        b'prod=24\n',
    ),
]


def register(reg):
    reg(
        'rk64013',
        'python',
        ['-B', '/tools/exp64013f.py', 'rk64013'],
        _TESTS,
        'https://github.com/aaronryank/rk-lang',
    )
