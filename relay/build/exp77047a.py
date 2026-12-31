D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _emit_lax_parts(text):
    out = []
    buf = []

    def flush():
        if buf:
            s = ''.join(buf)
            for j in range(0, len(s), 65536):
                out.append('output "' + s[j:j + 65536] + '"')
            buf.clear()

    for ch in text:
        o = ord(ch)
        if 32 <= o <= 126 and ch not in ('"', '\\'):
            buf.append(ch)
        else:
            flush()
            out.append(f'output ({o} as ascii)')
    flush()
    return out


def emit_lax(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cmds = _emit_lax_parts(left) + [f'output "{D}"'] + _emit_lax_parts(right)
    prog = 'start program {\n' + '\n'.join(cmds) + '\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def _escape_cole_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c == '\x07': out.append('\\a')
        elif o < 32 or o == 127: out.append(f'\\x{o:02x}')
        else: out.append(c)
    return ''.join(out)


def emit_cole(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if right.endswith('\n'):
        prog = (
            'import std::io::console as Console;\n'
            'let main = fn (args: [][]u8) -> i32 {\n'
            f'    Console::log("{_escape_cole_str(left)}{D}{_escape_cole_str(right[:-1])}");\n'
            '    return 0;\n'
            '};\n'
        )
    else:
        prog = (
            'import std::c as C;\n'
            'let main = fn (args: [][]u8) -> i32 {\n'
            f'    C::printf("%s", "{_escape_cole_str(left)}{D}{_escape_cole_str(right)}");\n'
            '    return 0;\n'
            '};\n'
        )
    res = Source(prog)
    res.raw = raw
    return res


def _emit_glass_parts(text):
    out = []
    buf = []

    def flush():
        if buf:
            s = ''.join(buf)
            for j in range(0, len(s), 65536):
                out.append('"' + s[j:j + 65536] + '"(_o)o.?')
            buf.clear()

    for ch in text:
        o = ord(ch)
        if 32 <= o <= 126 and ch not in ('"', '\\'):
            buf.append(ch)
        else:
            flush()
            out.append(f'<{o}>(_s)(ns).?(_o)o.?')
    flush()
    return out


def emit_glass(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cmds = ['(_o)O!(_s)S!'] + _emit_glass_parts(left) + [f'"{D}"(_o)o.?'] + _emit_glass_parts(right)
    prog = '{M[m' + ''.join(cmds) + ']}'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'lax77047': ['Lax', 'Extensible-syntax statically typed language with pattern-matching functions, wrest/wlabl, and type inference / QuickJS WASI'],
    'cole77047': ['Cole', 'Comptime-oriented statically typed language with fn closures, mut bindings, structs, switch tags, and namespaces / QuickJS WASI'],
    'glass77047': ['Glass', 'Gregor Richards 2005 postfix object-oriented stack esolang with classes, methods, loops, and built-in A/S/O/I/V classes / QuickJS WASI'],
}

wrap = {
    'lax77047': emit_lax,
    'cole77047': emit_cole,
    'glass77047': emit_glass,
}

tests = {
    'lax77047': [
        (
            'function { next leap year after {year} } wlabl { FindNextLeapYear }\n'
            'start program {\n'
            '    y = 2023\n'
            '    ny = next leap year after y\n'
            '    output "Next: " + (ny as string) + "\\n"\n'
            '}\n'
            'function { {year} is a leap year } {\n'
            '    if year % 400 == 0, return true\n'
            '    if year % 100 == 0, return false\n'
            '    if year % 4 == 0, return true\n'
            '    return false\n'
            '}\n'
            'function { {year} is not a leap year } { return not year is a leap year }\n'
            'FindNextLeapYear {\n'
            '    while year is not a leap year, year = year + 1\n'
            '    return year\n'
            '}\n',
            'Next: 2024\n',
        ),
        (
            '/* compute sum of squares */\n'
            'function { add nums {a} and {b} } wrest { a: integer, b: integer } { return a + b }\n'
            'start program {\n'
            '    sum total = 0\n'
            '    i = 1\n'
            '    while i <= 4 {\n'
            '        sum total = add nums sum total and (i ^ 2)\n'
            '        i = i + 1\n'
            '    }\n'
            '    output sum total\n'
            '    output ":"\n'
            '    output sum total is integer\n'
            '}\n',
            '30:true',
        ),
        (
            'start program {\n'
            '    arr1 = { 10, 20, 30 }\n'
            '    arr2 = string array of length 5\n'
            '    x = 7\n'
            '    y = type of x\n'
            '    if y == 0 and length of arr1 == 3 {\n'
            '        output arr1[1] + (length of arr2)\n'
            '    } else {\n'
            '        output 0\n'
            '    }\n'
            '}\n',
            '25',
        ),
    ],
    'cole77047': [
        (
            'import std::io::console as Console;\n'
            'let double = fn (n: i32) -> i32 {\n'
            '    return n * 2;\n'
            '};\n'
            'let main = fn (args: [][]u8) -> i32 {\n'
            '    let v = double(21);\n'
            '    if (v == 42) {\n'
            '        Console::log("Hello Cole!");\n'
            '    } else {\n'
            '        Console::log("fail");\n'
            '    }\n'
            '    return 0;\n'
            '};\n',
            'Hello Cole!\n',
        ),
        (
            'import std::io::console as Console;\n'
            'import std::math as Math;\n'
            'import std::string as String;\n'
            'import std::c as C;\n'
            'let Counter = struct {\n'
            '    val: mut i32,\n'
            '    step: i32,\n'
            '};\n'
            'let main = fn (args: [][]u8) -> i32 {\n'
            '    let c : mut Counter = ( 0, 3 );\n'
            '    let i : mut i32 = 0;\n'
            '    while i < 4 {\n'
            '        c.val = c.val + c.step * Math::sign(5);\n'
            '        i = i + 1;\n'
            '    }\n'
            '    let s = switch String::toStrSentinel(u32)(c.val, 0, C::Allocator) {\n'
            '        @ Some -> |txt| txt,\n'
            '        @ None -> "err",\n'
            '    };\n'
            '    Console::log(s);\n'
            '    return 0;\n'
            '};\n',
            '12\n',
        ),
        (
            'import std::c as C;\n'
            'let main = fn (args: [][]u8) -> i32 {\n'
            '    let a : i32 = 10;\n'
            '    let b : i32 = 3;\n'
            '    let pick = if (a > 5 and !(b > 5)) cast(a + b) else 0;\n'
            '    C::printf("%s", "res=");\n'
            '    C::printf(pick);\n'
            '    return 0;\n'
            '};\n',
            'res=13',
        ),
    ],
    'glass77047': [
        (
            '{M[m(_o)O!"Hello World!"(_o)o.?]}',
            'Hello World!',
        ),
        (
            '{F[f(_a)A!(_o)O!(_t)$(_n)1=,(_isle)(_n)*<2>(_a)(le).?=/(_isle)<1>^\\(_n)*<1>(_a)s.?(_t)f.?(_n)*<2>(_a)s.?(_t)f.?(_a)a.?]}'
            '{M[m(_a)A!(_f)F!(_o)O!(_n)<1>=(_nlm)<1>=/(_nlm)(_n)*(_f)f.?(_o)(on).?" "(_o)o.?(_n)(_n)*<1>(_a)a.?=(_nlm)(_n)*<8>(_a)(le).?=\\]}',
            '1 1 2 3 5 8 13 21 ',
        ),
        (
            "{P[(c__)v\"abcde\"=][(go)(_o)O!(_s)S!v*<2>(_s)d.?(_o)o.?\"-\"(_o)o.?(_o)o.?v*(_s)l.?(_o)(on).?]}'test'{M[m(_p)P!(_p)(go).?]}",
            'cde-ab5',
        ),
    ],
}

bad = {
    'lax77047': 'start program {\n    x = true\n    x = "false"\n    output x\n}\n',
    'cole77047': 'import std::io::console as Console;\nlet main = fn (args: [][]u8) -> i32 {\n    let x : i32 = 1;\n    x = 2;\n    Console::log("nope");\n    return 0;\n};\n',
    'glass77047': '{X[m(_o)O!"bad"(_o)o.?]}',
}


def register(reg):
    reg(
        'lax77047',
        'qjs',
        ['--std', '--script', '/tools/exp77047a_lax77047.js'],
        tests['lax77047'],
        'https://github.com/swedishvegan/complax',
    )
    reg(
        'cole77047',
        'qjs',
        ['--std', '--script', '/tools/exp77047a_cole77047.js'],
        tests['cole77047'],
        'https://codeberg.org/ysufender/Cole',
    )
    reg(
        'glass77047',
        'qjs',
        ['--std', '--script', '/tools/exp77047a_glass77047.js'],
        tests['glass77047'],
        'https://esolangs.org/wiki/Glass',
    )
