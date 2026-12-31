import json

D = '__INSERT_TABLE__'
K = 'ipp81042'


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


def emit_ipp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'printf("%s", "{_esc(left)}{D}{_esc(right)}")\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@IPP_SLOT@@'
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
    K: ['Ipp', 'Ipp game scripting language (var/let, closures, lambdas, classes/inheritance, match, try/catch, yield generators, comprehensions, print/printf) / QuickJS'],
}

wrap = {K: emit_ipp}

bad = {
    K: [
        'let x = 1\nx = 2\n',
        'print(missing_symbol)\n',
        'var a = 1 / 0\n',
    ]
}


def register(reg):
    t1 = (
        'class Point {\n'
        '    func init(x, y) {\n'
        '        this.x = x\n'
        '        this.y = y\n'
        '    }\n'
        '    func __add__(other) {\n'
        '        return Point(this.x + other.x, this.y + other.y)\n'
        '    }\n'
        '    func __str__() {\n'
        '        return "(" + this.x + ", " + this.y + ")"\n'
        '    }\n'
        '}\n'
        'var p = Point(1, 2) + Point(3, 4)\n'
        'print(p)\n'
    )
    t2 = (
        'func fibonacci(n) {\n'
        '    var a = 0\n'
        '    var b = 1\n'
        '    var count = 0\n'
        '    while count < n {\n'
        '        yield a\n'
        '        var temp = a\n'
        '        a = b\n'
        '        b = temp + b\n'
        '        count += 1\n'
        '    }\n'
        '}\n'
        'var fibs = []\n'
        'for n in fibonacci(7) {\n'
        '    fibs += [n]\n'
        '}\n'
        'var evens = [x * x for x in 1..6 if x % 2 == 0]\n'
        'print(fibs, evens)\n'
    )
    t3 = (
        'var name = null ?? "Ipp"\n'
        'var a, b = [10, 20]\n'
        'var res = ""\n'
        'try {\n'
        '    var x = 1 / 0\n'
        '} catch e {\n'
        '    res = "caught"\n'
        '} finally {\n'
        '    res += "-fin"\n'
        '}\n'
        'match b {\n'
        '    case 10 => print("ten")\n'
        '    case 20 => printf("%s:%d:%s\\n", name, a + b, res)\n'
        '    default => print("other")\n'
        '}\n'
    )
    tests = [
        (t1, '(4, 6)\n'),
        (t2, '[0, 1, 1, 2, 3, 5, 8] [4, 16, 36]\n'),
        (t3, 'Ipp:30:caught-fin\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp81042e_ipp.js'], tests, 'https://github.com/authorss81/Ipp')
