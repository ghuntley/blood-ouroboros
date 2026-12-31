D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def emit_zirc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('zirc showf wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'showf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_bridgescript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'lib ("libc") {\n'
        '    i32 write(i32, array<ui8>@, ui32);\n'
        '} libc;\n'
        'string msg = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'array<ui8> buf @= str2arr(msg);\n'
        'libc.write(1, buf, sizeof(buf));\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_thirstylang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Thirsty-lang pour wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'pour "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_sprite(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('sprite print wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_netuno(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'import console\n'
        'def main()\n'
        '  console.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '  return 0\n'
        'end\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'zirc82003': [
        'zirc',
        'Zirc lightweight language (~ comments, fun ... (type): ... end, let x: type, for i in a..b:, lists, showf) / QuickJS WASI',
    ],
    'bridgescript82003': [
        'Bridgescript',
        'BridgeScript statically typed C-like scripting language (i32/ui8/string, struct, array<T, d>, @=/@/@@, str2arr, error(e), lib FFI) / QuickJS WASI',
    ],
    'thirstylang82003': [
        'Thirsty-lang',
        'Thirsty-lang governance-first language (drink, pour, glass with requires/ensures, fountain classes, refill/times, spillage/throw) / QuickJS WASI',
    ],
    'sprite82003': [
        'sprite',
        'Sprite embeddable scripting language (let, fn closures, if/else, while, return, print, f64/string/bool/nil) / QuickJS WASI',
    ],
    'netuno82003': [
        'netuno',
        'Netuno statically typed BASIC-like modular language (import console, def ... end, var, 0u, if =>, while ... next, console.write) / QuickJS WASI',
    ],
}

wrap = {
    'zirc82003': emit_zirc,
    'bridgescript82003': emit_bridgescript,
    'thirstylang82003': emit_thirstylang,
    'sprite82003': emit_sprite,
    'netuno82003': emit_netuno,
}

tests = {
    'zirc82003': [
        (
            '~ Recursive factorial and list loop\n'
            'fun fact(n) (int):\n'
            '  if n == 0:\n'
            '    return 1\n'
            '  else:\n'
            '    return n * fact(n - 1)\n'
            '  end\n'
            'end\n'
            'let xs: list = [10, 20, 30]\n'
            'for i in 0..len(xs):\n'
            '  showf("xs[%d] = %d", i, xs[i])\n'
            'end\n'
            'showf("fact(5) = %d", fact(5))\n',
            'xs[0] = 10\nxs[1] = 20\nxs[2] = 30\nfact(5) = 120\n',
        ),
        (
            'let total: int = 0\n'
            'let k: int = 1\n'
            'while k <= 6:\n'
            '  if k % 2 == 0:\n'
            '    total = total + k\n'
            '  elif k == 5:\n'
            '    total = total + 10\n'
            '  end\n'
            '  k = k + 1\n'
            'end\n'
            'showf("sum=%d", total)\n',
            'sum=22\n',
        ),
        (
            'let pi: float = 3.14\n'
            'let ok: bool = true\n'
            'if ok and pi > 3.0:\n'
            '  showf("%s:%f", "pi", pi)\n'
            'end\n',
            'pi:3.14\n',
        ),
    ],
    'bridgescript82003': [
        (
            'lib ("libc") {\n'
            '    i32 write(i32, array<ui8>@, ui32);\n'
            '} libc;\n'
            'struct Pair {\n'
            '    ui32 a;\n'
            '    ui32 b;\n'
            '};\n'
            'function ui32 GetSum(ui32@ x, ui32@ y) {\n'
            '    return x + y;\n'
            '}\n'
            'Pair p;\n'
            'p.a = 0x10;\n'
            'p.b = 1010b;\n'
            'if (GetSum(p.a, p.b) == 26) {\n'
            '    string ok = "sum26\\n";\n'
            '    array<ui8> b @= str2arr(ok);\n'
            '    libc.write(1, b, sizeof(b));\n'
            '}\n',
            'sum26\n',
        ),
        (
            'lib ("libc") {\n'
            '    i32 puts(array<ui8>@);\n'
            '} libc;\n'
            'function ui32 F0(ui32 a) { return a + 1; }\n'
            'function ui32 F1(ui32 a) { return a + 2; }\n'
            'function bool SwapRef(ui32@@ r) {\n'
            '    ui32 v = 42;\n'
            '    r @= v;\n'
            '    return true;\n'
            '}\n'
            'array<function<F0>, 2> fns;\n'
            'fns[0] = F0;\n'
            'fns[1] = F1;\n'
            'ui32 x = 10;\n'
            'SwapRef(x);\n'
            'if (x == 42 && fns[1](10) == 12) {\n'
            '    libc.puts(str2arr("ref-fn-ok"));\n'
            '}\n',
            'ref-fn-ok\n',
        ),
        (
            'lib ("libc") {\n'
            '    i32 write(i32, array<ui8>@, ui32);\n'
            '} libc;\n'
            'function i8 divZero() {\n'
            '    ui32 v0 = 100, v1 = 0;\n'
            '    v0 = v0 / v1;\n'
            '    return 0;\n'
            '}\n'
            'divZero();\n'
            'error (e) {\n'
            '    string s = e.name;\n'
            '    libc.write(1, str2arr(s), sizeof(s));\n'
            '}\n',
            'DivisionByZero',
        ),
    ],
    'thirstylang82003': [
        (
            'glass greet(name) {\n'
            '    return "hello, " + name + "!"\n'
            '}\n'
            'drink message = greet("governed world")\n'
            'pour message\n',
            'hello, governed world!\n',
        ),
        (
            'fountain Counter {\n'
            '    count: Int\n'
            '    glass init(self) { self.count = 0 }\n'
            '    glass increment(self) {\n'
            '        self.count = self.count + 1\n'
            '        return self.count\n'
            '    }\n'
            '}\n'
            'drink c = new Counter()\n'
            'times 3 { c.increment() }\n'
            'pour c.count\n',
            '3\n',
        ),
        (
            'glass double_pos(amt) requires amt > 0 ensures result >= 2 {\n'
            '    return amt * 2\n'
            '}\n'
            'drink acc = 0\n'
            'drink i = 1\n'
            'refill i <= 4 {\n'
            '    acc = acc + double_pos(i)\n'
            '    i = i + 1\n'
            '}\n'
            'try {\n'
            '    if acc == 20 { throw "ok" }\n'
            '} spillage (e) {\n'
            '    pour e + ":" + acc\n'
            '}\n',
            'ok:20\n',
        ),
    ],
    'sprite82003': [
        (
            'let x = 2 + 3 * 4\n'
            'print(x)\n'
            'let name = "world"\n'
            'print("hello " + name)\n',
            '14\nhello world\n',
        ),
        (
            'fn fact(n) {\n'
            '    if n <= 1 {\n'
            '        return 1\n'
            '    }\n'
            '    return n * fact(n - 1)\n'
            '}\n'
            'let i = 1\n'
            'let sum = 0\n'
            'while i <= 10 {\n'
            '    sum = sum + i\n'
            '    i = i + 1\n'
            '}\n'
            'print(fact(5))\n'
            'print(sum)\n',
            '120\n55\n',
        ),
        (
            'fn make_counter() {\n'
            '    let count = 0\n'
            '    fn increment() {\n'
            '        count = count + 1\n'
            '        return count\n'
            '    }\n'
            '    return increment\n'
            '}\n'
            'let counter = make_counter()\n'
            'print(counter())\n'
            'print(counter())\n',
            '1\n2\n',
        ),
    ],
    'netuno82003': [
        (
            'import console\n'
            'def fibonacci(n: uint): uint\n'
            '  if n == 0u => return 0u\n'
            '  if n == 1u => return 1u\n'
            '  return fibonacci(n - 1u) + fibonacci(n - 2u)\n'
            'end\n'
            'def main()\n'
            '  var n = uint("7")\n'
            '  n = fibonacci(n)\n'
            '  console.write("Result: " + n + "\\n")\n'
            '  return 0\n'
            'end\n',
            'Result: 13\n',
        ),
        (
            'import console\n'
            'def main()\n'
            '  var i: int = 1\n'
            '  var total: int = 0\n'
            '  while i <= 5\n'
            '    total = total + i\n'
            '    i = i + 1\n'
            '  next\n'
            '  console.write("sum=" + total)\n'
            '  return 0\n'
            'end\n',
            'sum=15',
        ),
        (
            'import console\n'
            'def classify(x: int): string\n'
            '  if x > 0\n'
            '    return "pos"\n'
            '  else\n'
            '    return "nonpos"\n'
            '  end\n'
            'end\n'
            'def main()\n'
            '  console.write(classify(3) + ":" + classify(0) + "\\n")\n'
            '  return 0\n'
            'end\n',
            'pos:nonpos\n',
        ),
    ],
}

bad = {
    'zirc82003': 'showf("%d", undefined_var)\n',
    'bridgescript82003': 'i32 x = missing_var;\n',
    'thirstylang82003': 'glass f(x) requires x > 0 { return x }\npour f(0)\n',
    'sprite82003': 'print(undefined_var)\n',
    'netuno82003': 'import console\ndef main()\n  console.write(missing_var)\nend\n',
}


def register(reg):
    reg(
        'zirc82003',
        'qjs',
        ['--std', '--script', '/tools/exp82003a_zirc82003.js'],
        tests['zirc82003'],
        'https://github.com/zirc-associates/zirc',
    )
    reg(
        'bridgescript82003',
        'qjs',
        ['--std', '--script', '/tools/exp82003a_bridgescript82003.js'],
        tests['bridgescript82003'],
        'https://github.com/bridgescript/Bridgescript',
    )
    reg(
        'thirstylang82003',
        'qjs',
        ['--std', '--script', '/tools/exp82003a_thirstylang82003.js'],
        tests['thirstylang82003'],
        'https://github.com/IAmSoThirsty/Thirsty-lang',
    )
    reg(
        'sprite82003',
        'qjs',
        ['--std', '--script', '/tools/exp82003a_sprite82003.js'],
        tests['sprite82003'],
        'https://github.com/pavanchow/sprite',
    )
    reg(
        'netuno82003',
        'qjs',
        ['--std', '--script', '/tools/exp82003a_netuno82003.js'],
        tests['netuno82003'],
        'https://github.com/ezequias2d/netuno',
    )
