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

def _emit_runic_chunk(s):
    parts = []
    buf = []
    def flush():
        if buf:
            parts.append('"' + ''.join(buf) + '"$')
            buf.clear()
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c != '"':
            buf.append(c)
        else:
            flush()
            hi, lo = divmod(o, 16)
            parts.append('%x44**%x+k$' % (hi, lo))
    flush()
    return ''.join(parts)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '>' + _emit_runic_chunk(left) + '"' + D + '"$' + _emit_runic_chunk(right) + ';\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'runic64016': ['Runic Enchantments', 'Draco18s Runic Enchantments 2D stack-based multi-IP grid language (>, ", k, q, $, @, ;) / QuickJS WASI'],
}

wrap = {'runic64016': emit}

tests = {
    'runic64016': [
        (
            '>67*akq$;\n',
            '42\n',
        ),
        (
            '>"Hello, " "World"q$;\n',
            'Hello, World',
        ),
        (
            '>3:1-?\\;"zero"@\n      \\54+akq$;\n',
            '9\n',
        ),
    ],
}

bad = {
    'runic64016': '>+;\n',
}

def register(reg):
    reg(
        'runic64016',
        'qjs',
        ['--std', '--script', '/tools/exp64016c_runic64016.js'],
        tests['runic64016'],
        'github.com/Draco18s/RunicEnchantments',
    )
