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


def emit_vaja(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_blawny(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('blawny println wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_steamboat(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'island Main\n'
        'port Start\n'
        'lock []\n'
        'canal\n'
        'chars "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'dump\n'
        'collate\n'
        'halt\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_vitae(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('vitae say wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'born\nsay "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\ndie\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'vaja84003': [
        'Vaja-Lang',
        'Vaja dynamic functional language (immutable let/destructuring, pattern-matched fn, pipes |> / <|, << / >> composition, Array/String stdlib) / QuickJS WASI',
    ],
    'blawny84003': [
        'Blawny',
        'Blawny statically-typed HM + row-polymorphic language (val, => lambdas, recursive function, space-sensitive lists/maps/sets, println) / QuickJS WASI',
    ],
    'steamboat84003': [
        'SteamBoat',
        'SteamBoat steam-era esoteric language (island/port/lock pattern matching, canal stations, cargo stack, arithmetic, aez/agz, collate/halt) / QuickJS WASI',
    ],
    'vitae84003': [
        'vitae',
        'Vitae esoteric language (born/die blocks, thing ... is ..., say ..., N times ... done loops, listen ... into ...) / QuickJS WASI',
    ],
}

wrap = {
    'vaja84003': emit_vaja,
    'blawny84003': emit_blawny,
    'steamboat84003': emit_steamboat,
    'vitae84003': emit_vitae,
}

tests = {
    'vaja84003': [
        (
            'let myList = [1, 2, 3]\n'
            'let myLongerList = myList ++ [4, 5, 6]\n'
            'Array.map(fn (x) -> x * 2, myLongerList)\n',
            '[2, 4, 6, 8, 10, 12]\n',
        ),
        (
            'fn greet("ringo") -> "ringo drums"\n'
            'fn greet(name) -> name ++ " sings"\n'
            'let trimAndCapitalize = String.capitalize << String.trim\n'
            'let a = trimAndCapitalize("   hello world")\n'
            'let b = greet("ringo")\n'
            'let c = greet("john")\n'
            'let [x, [y, z]] = [10, [20, 30]]\n'
            'IO.puts(a ++ "|" ++ b ++ "|" ++ c)\n'
            'x + y + z\n',
            'Hello world|ringo drums|john sings\n60\n',
        ),
        (
            'let kind = 1.1 |> type()\n'
            'let isTrue = if (2 > 1) "yes" else "no" end\n'
            'let n = String.len("my string")\n'
            'IO.puts(kind)\n'
            'IO.puts(n)\n'
            'isTrue ++ "\\n"\n',
            'float\n9\nyes\n',
        ),
    ],
    'blawny84003': [
        (
            'function fact(n)\n'
            '  return if (n < 2) (\n'
            '    1\n'
            '  ) else (\n'
            '    n * fact(n - 1)\n'
            '  )\n'
            'println(fact(5))\n',
            '120\n',
        ),
        (
            'val list2 = [\n'
            '  1\n'
            '  2\n'
            '  3\n'
            '  4\n'
            ']\n'
            'function fold_left(list)\n'
            '  return (z) => (f) => {\n'
            '    if (isEmpty(list)) z else fold_left(tail(list))(f(z, head(list)))(f)\n'
            '  }\n'
            'val sum = fold_left(list2)(0)((a, b) => a + b)\n'
            'val map = %["A": 10, "B": 20]\n'
            'println(sum + (map Map#get "B"))\n',
            '30\n',
        ),
        (
            '/* nested /* comment */ test */\n'
            'function add(o)\n'
            '  return o.x + o.y\n'
            'val p1 = { x: 100BY, y: 20S }\n'
            'val p2 = { x: 3L, y: 4, z: "extra" }\n'
            'val s: * = (100 :> *)\n'
            'println(add(p1) + add(p2))\n'
            'println(s)\n',
            '127\n100\n',
        ),
    ],
    'steamboat84003': [
        (
            'island England\n'
            'port London\n'
            'lock []\n'
            'canal goto Jakarta, Java\n'
            '\n'
            'port Bristol\n'
            'lock _[]\n'
            'canal out goto Bristol\n'
            'lock []\n'
            'canal collate halt\n'
            '\n'
            'island Java\n'
            'port Jakarta\n'
            'lock []\n'
            'canal\n'
            'chars "Ahoy There!"\n'
            'goto Bristol, England\n',
            'Ahoy There!',
        ),
        (
            'island Forge\n'
            'port Entry\n'
            'lock []\n'
            'canal\n'
            'lit 50\n'
            'lit 15\n'
            'add\n'
            'lit 1\n'
            'add\n'
            'dupe\n'
            'inc\n'
            'swp\n'
            'out\n'
            'out\n'
            'collate\n'
            'halt\n',
            'BC',
        ),
        (
            'island Harbor\n'
            'port Gate\n'
            'lock []\n'
            'canal\n'
            'lit 3\n'
            'goto Loop\n'
            '\n'
            'port Loop\n'
            'lock _[]\n'
            'canal\n'
            'agz\n'
            'dec\n'
            'lit \'*\'\n'
            'out\n'
            'goto Loop\n'
            '\n'
            'lock _[]\n'
            'canal\n'
            'del\n'
            'collate\n'
            'halt\n',
            '***',
        ),
    ],
    'vitae84003': [
        (
            'born\n'
            '  thing hello is "Hello World and"\n'
            '  thing bond is 007\n'
            '  say hello, bond\n'
            'die\n',
            'Hello World and 7\n',
        ),
        (
            'born\n'
            '  thing a is "Hi"\n'
            '  thing b is "\\tVitae"\n'
            '  3 times\n'
            '    say a, b\n'
            '  done\n'
            'die\n',
            'Hi \tVitae\nHi \tVitae\nHi \tVitae\n',
        ),
        (
            'born\n'
            '  thing n is 2\n'
            '  thing acc is 1\n'
            '  4 times\n'
            '    thing acc is acc * n\n'
            '  done\n'
            '  say "pow=", acc\n'
            'die\n',
            'pow= 16\n',
        ),
    ],
}

bad = {
    'vaja84003': 'let x = 1\nx = 2\n',
    'blawny84003': 'val x = 1 + "oops"\nprintln(x)\n',
    'steamboat84003': 'island A\nport P\nlock []\ncanal goto Missing, Nowhere\n',
    'vitae84003': 'say "missing born and die"\n',
}


def register(reg):
    reg(
        'vaja84003',
        'qjs',
        ['--std', '--script', '/tools/exp84003a_vaja84003.js'],
        tests['vaja84003'],
        'https://github.com/marteinn/Vaja-Lang',
    )
    reg(
        'blawny84003',
        'qjs',
        ['--std', '--script', '/tools/exp84003a_blawny84003.js'],
        tests['blawny84003'],
        'https://github.com/kmizu/Blawny',
    )
    reg(
        'steamboat84003',
        'qjs',
        ['--std', '--script', '/tools/exp84003a_steamboat84003.js'],
        tests['steamboat84003'],
        'https://github.com/assert-justice/SteamBoat',
    )
    reg(
        'vitae84003',
        'qjs',
        ['--std', '--script', '/tools/exp84003a_vitae84003.js'],
        tests['vitae84003'],
        'https://github.com/amar-laksh/vitae',
    )
