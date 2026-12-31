import json

D = '__INSERT_TABLE__'
K = 'golo64014'


class Source(str):
    pass


def _esc(s):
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
            out.append(f'\\u{o:04x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunks(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit_golo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['module Main\n\nfunction main = |args| {\n']
    for ch in _chunks(left):
        lines.append(f'  print("{_esc(ch)}")\n')
    lines.append(f'  print("{D}")\n')
    for ch in _chunks(right):
        lines.append(f'  print("{_esc(ch)}")\n')
    lines.append('}\n')
    res = Source(''.join(lines))
    res.raw = raw
    res.k = K
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"const d = '__INSERT_TABLE__';\nstd.out.puts({json.dumps(body)}.split({json.dumps(m)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({m!r}, d), end='')\n"


labels = {
    K: ['Golo', 'Eclipse Golo dynamic JVM language with |args| closures, let/var, match/case, and collections / QuickJS'],
}

wrap = {K: emit_golo}

bad = {
    K: [
        'function main = |args| { println("missing module") }\n',
        'module Main\nfunction main = |args| {\n  let x = 1\n  x = 2\n}\n',
        'module Main\nfunction main = |args| {\n  println(missingSym)\n}\n',
    ]
}


def register(reg):
    tests = [
        (
            'module Fib\n\n'
            'function fib = |n| {\n'
            '  if n <= 1 {\n'
            '    return n\n'
            '  }\n'
            '  return fib(n - 1) + fib(n - 2)\n'
            '}\n\n'
            'function main = |args| {\n'
            '  let xs = list[1, 2, 3, 4]\n'
            '  var acc = 0\n'
            '  foreach x in xs {\n'
            '    acc = acc + x * x\n'
            '  }\n'
            '  println(str(fib(7), ":", acc))\n'
            '}\n',
            '13:30\n',
        ),
        (
            'module Greet\n\n'
            'function classify = |n| -> match {\n'
            '  when n < 0 then "neg"\n'
            '  when n == 0 then "zero"\n'
            '  otherwise "pos"\n'
            '}\n\n'
            'function main = |args| {\n'
            '  let m = map[["a", 10], ["b", 20]]\n'
            '  print(classify(-1), ",", classify(0), ",", m:get("b"))\n'
            '}\n',
            'neg,zero,20',
        ),
        (
            'module Loops\n\n'
            'function main = |args| {\n'
            '  let mul = |a, b| -> a * b\n'
            '  var p = 1\n'
            '  for (var i = 1, i <= 5, i = i + 1) {\n'
            '    p = mul(p, i)\n'
            '  }\n'
            '  println(p)\n'
            '}\n',
            '120\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp64014e_golo.js'], tests, 'https://golo-lang.org/')
