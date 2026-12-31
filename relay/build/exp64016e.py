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

def _escape_terra_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    for i in range(0, len(left), 8192):
        stmts.append('io.write("' + _escape_terra_str(left[i:i+8192]) + '")')
    stmts.append('io.write("' + D + '")')
    for i in range(0, len(right), 8192):
        stmts.append('io.write("' + _escape_terra_str(right[i:i+8192]) + '")')
    prog = '\n'.join(stmts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'terra64016': ['Terra', 'Stanford Terra Lua-staged low-level language (terra, struct, var, [escape], `quote) / CPython WASI'],
}

wrap = {'terra64016': emit}

tests = {
    'terra64016': [
        (
            'struct Vec2 { x : int; y : int; }\nterra dot(a : Vec2, b : Vec2) : int\n  return a.x * b.x + a.y * b.y\nend\nprint(dot(Vec2 { 3, 4 }, Vec2 { 5, 6 }))\n',
            '39\n',
        ),
        (
            'function make_mul(k)\n  return terra(x : int) : int\n    return x * [k]\n  end\nend\nlocal mul7 = make_mul(7)\nprint(mul7(6))\n',
            '42\n',
        ),
        (
            'terra fact(n : int) : int\n  var acc : int = 1\n  for i = 2, n do\n    acc = acc * i\n  end\n  return acc\nend\nprint(fact(6))\n',
            '720\n',
        ),
    ],
}

bad = {
    'terra64016': 'print(undefined_terra_sym)\n',
}

def register(reg):
    reg(
        'terra64016',
        'python',
        ['-B', '/tools/exp64016e.py', 'terra64016'],
        tests['terra64016'],
        'pldb.io/concepts/terra.html',
    )
