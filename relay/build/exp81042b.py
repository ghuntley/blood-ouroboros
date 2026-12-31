import json

D = '__INSERT_TABLE__'
K = 'zymcli81042'


class Source(str):
    pass


def _esc(s):
    if not s:
        return s
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s:
        if all(32 <= ord(c) < 127 for c in s):
            return s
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


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def emit_zym(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zym print() requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'print("{_esc(left)}{D}{_esc(right)}");\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@ZYM_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'let enc = "";\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  const c = d.charCodeAt(i);\n'
        '  if (c === 92) enc += "\\\\\\\\";\n'
        '  else if (c === 34) enc += "\\\\\\"";\n'
        '  else if (c === 10) enc += "\\\\n";\n'
        '  else if (c === 13) enc += "\\\\r";\n'
        '  else if (c === 9) enc += "\\\\t";\n'
        '  else if (c < 32 || c >= 127) enc += "\\\\x" + c.toString(16).padStart(2, "0");\n'
        '  else {\n'
        '    let j = i + 1;\n'
        '    while (j < d.length) {\n'
        '      const cc = d.charCodeAt(j);\n'
        '      if (cc === 92 || cc === 34 || cc === 10 || cc === 13 || cc === 9 || cc < 32 || cc >= 127) break;\n'
        '      j++;\n'
        '    }\n'
        '    enc += d.slice(i, j);\n'
        '    i = j - 1;\n'
        '  }\n'
        '}\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "def _esc(s):\n"
        "    if '\\\\' not in s and '\"' not in s and '\\n' not in s and '\\r' not in s and '\\t' not in s and all(32 <= ord(c) < 127 for c in s):\n"
        "        return s\n"
        "    out = []\n"
        "    for ch in s:\n"
        "        o = ord(ch)\n"
        "        if ch == '\\\\': out.append('\\\\\\\\')\n"
        "        elif ch == '\"': out.append('\\\\\"')\n"
        "        elif ch == '\\n': out.append('\\\\n')\n"
        "        elif ch == '\\r': out.append('\\\\r')\n"
        "        elif ch == '\\t': out.append('\\\\t')\n"
        "        elif o < 32 or o >= 127: out.append(f'\\\\x{o:02x}')\n"
        "        else: out.append(ch)\n"
        "    return ''.join(out)\n"
        f"print({body!r}.replace({slot!r}, _esc(d)), end='')\n"
    )


labels = {
    K: ['zym-cli', 'Zym scripting language (func closures, @tco tail-call directive, struct/enum, Cont prompts, print) / QuickJS'],
}

wrap = {K: emit_zym}

bad = {
    K: [
        'print("unclosed);\n',
        'print(undefined_var);\n',
        'var x = 1 / 0;\n',
    ]
}


def register(reg):
    t1 = (
        'func fibonacci(n) {\n'
        '    if (n < 2) return n;\n'
        '    return fibonacci(n - 1) + fibonacci(n - 2);\n'
        '}\n'
        'func makeGreeter(greeting) {\n'
        '    return func(name) {\n'
        '        print(greeting + ", " + name + "!");\n'
        '    };\n'
        '}\n'
        'print(fibonacci(10));\n'
        'var hello = makeGreeter("Hello");\n'
        'hello("world");\n'
    )
    t2 = (
        'struct Point { x, y }\n'
        'enum Color { Red, Green, Blue }\n'
        'var p = Point(3, 4);\n'
        'var dist = sqrt(pow(p.x, 2) + pow(p.y, 2));\n'
        'var c = Color.Green;\n'
        'print(str(dist) + ":" + str(c == Color.Green));\n'
    )
    t3 = (
        '@tco aggressive\n'
        'func sum(n, acc) {\n'
        '    if (n == 0) return acc;\n'
        '    return sum(n - 1, acc + n);\n'
        '}\n'
        'var tag = Cont.newPrompt("fiber");\n'
        'var aborted = Cont.withPrompt(tag, func() {\n'
        '    Cont.capture(tag, 77);\n'
        '    return 99;\n'
        '});\n'
        'print(str(sum(5000, 0)) + ":" + str(aborted));\n'
    )
    tests = [
        (t1, '55\nHello, world!\n'),
        (t2, '5:true\n'),
        (t3, '12502500:77\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp81042b_zym.js'], tests, 'https://github.com/zym-lang/zym-cli')
