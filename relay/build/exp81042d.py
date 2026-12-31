import json

D = '__INSERT_TABLE__'
K = 'sablinelang81042'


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


def emit_sabline(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sabline print() requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'print("{_esc(left)}{D}{_esc(right)}")\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@SABLINE_SLOT@@'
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
    K: ['sabline-lang', 'Sabline capability- and contract-verified language (requires/ensures, uses effects, records, Secret/declassify, keep_if, json_*) / QuickJS'],
}

wrap = {K: emit_sabline}

bad = {
    K: [
        'fn f(x: Int) -> Int ensures result >= 0 { return x - 10 }\nprint(f(5))\n',
        'fn silent() -> Int { print("denied")\n return 1 }\nsilent()\n',
        'let s = secret_of("tok")\nprint(s)\n',
    ]
}


def register(reg):
    t1 = (
        'record Rule { percent: Int, above: Int, flat: Int, cap: Int }\n'
        'fn discount_for(total: Int, rule: Rule) -> Int\n'
        '    requires total >= 0\n'
        '    requires rule.percent >= 0\n'
        '    ensures result >= 0\n'
        '    ensures total - result >= 0\n'
        '{\n'
        '    let off = 0\n'
        '    if total >= rule.above {\n'
        '        off = (total * rule.percent) / 100\n'
        '    }\n'
        '    off = off + rule.flat\n'
        '    if off > rule.cap { off = rule.cap }\n'
        '    if off > total { off = total }\n'
        '    return off\n'
        '}\n'
        'let r = Rule(percent: 15, above: 100, flat: 5, cap: 30)\n'
        'print(format("off1={}, off2={}", discount_for(200, r), discount_for(2, r)))\n'
    )
    t2 = (
        'let xs = [1, 2, 3, 4, 5, 6]\n'
        'let evens = keep_if(xs, fn(n: Int) -> Bool { return n % 2 == 0 })\n'
        'let doc = json_of(Rule_unused_not_needed: 0)\n'
    )
    # Use valid Sabline syntax in t2: record + json_of + json_get + json_int + keep_if
    t2 = (
        'record Person { name: Text, age: Int }\n'
        'let xs = [1, 2, 3, 4, 5, 6]\n'
        'let evens = keep_if(xs, fn(n: Int) -> Bool { return n % 2 == 0 })\n'
        'let doc = json_of(Person(name: "ada", age: 36))\n'
        'print(format("{}:{}:{}", evens, json_get(doc, "name"), json_int(doc, "age")))\n'
    )
    t3 = (
        'fn check_secret(k: Secret of Text) -> Text uses declassify {\n'
        '    let ok = declassify(k == "open", "auth check")\n'
        '    if ok { return "granted" }\n'
        '    return "denied"\n'
        '}\n'
        'let sec = secret_of("open")\n'
        'print(check_secret(sec))\n'
    )
    tests = [
        (t1, 'off1=30, off2=2\n'),
        (t2, '[2, 4, 6]:ada:36\n'),
        (t3, 'granted\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp81042d_sabline.js'], tests, 'https://github.com/gowrishankar-infra/sabline-lang')
