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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        "io.write('" + _escape_py_str(left) + "')\n"
        "io.write('" + D + "')\n"
        "io.write('" + _escape_py_str(right) + "')\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'luau77024': [
        'luau',
        'Gradually typed Lua derivative (type records, : annotations, +=, continue, if-expr) / QuickJS WASI',
    ],
}

wrap = {'luau77024': emit}

tests = {
    'luau77024': [
        (
            'type Point = { x: number, y: number }\n'
            'local p: Point = { x = 1, y = 2 }\n'
            'print(p.x, p.y)\n',
            '1\t2\n',
        ),
        (
            'local function sum_odds(n: number): number\n'
            '    local total: number = 0\n'
            '    for i = 1, n do\n'
            '        if i % 2 == 0 then\n'
            '            continue\n'
            '        end\n'
            '        total += i\n'
            '    end\n'
            '    return total\n'
            'end\n'
            'print(sum_odds(9))\n',
            '25\n',
        ),
        (
            'local tag = if 3 < 5 then "pass" else "fail"\n'
            'io.write(tag .. ":" .. tostring(6 * 7) .. "\\n")\n',
            'pass:42\n',
        ),
    ],
}

bad = {
    'luau77024': (
        'type Point = { x: number, y: number }\n'
        'local p = { x = 1, y = 2 }\n'
        'print(p.z)\n'
    ),
}


def register(reg):
    reg(
        'luau77024',
        'qjs',
        ['--std', '--script', '/tools/exp77024c_luau77024.js'],
        tests['luau77024'],
        'https://pldb.io/concepts/luau.html',
    )
