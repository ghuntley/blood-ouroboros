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

def _escape_ffp_str(s):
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
    parts = []
    for i in range(0, len(left), 8192):
        parts.append('"' + _escape_ffp_str(left[i:i+8192]) + '"')
    parts.append('"' + D + '"')
    for i in range(0, len(right), 8192):
        parts.append('"' + _escape_ffp_str(right[i:i+8192]) + '"')
    prog = '(cat : <' + ','.join(parts) + '>)\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'ffp60004': ['FFP', 'Backus Formal Functional Programming (applications, sequences, metacomposition, def) / QuickJS WASI'],
}

wrap = {'ffp60004': emit}

tests = {
    'ffp60004': [
        (
            '((/ : +) : <1, 2, 3, 4>)',
            '10',
        ),
        (
            '((@ : (bu : *, 2)) : <3, 4, 5>)',
            '<6, 8, 10>',
        ),
        (
            'def ip == (o : (/ : +), (@ : *), trans)\n(ip : <<1, 2, 3>, <4, 5, 6>>)',
            '32',
        ),
        (
            '((-> : (o : eq, [1, 2]), (const : "same"), (const : "diff")) : <5, 5>)',
            'same',
        ),
    ],
}

bad = {
    'ffp60004': '((/ : +) : <>)',
}

def register(reg):
    reg(
        'ffp60004',
        'qjs',
        ['--std', '--script', '/tools/exp60004b_ffp60004.js'],
        tests['ffp60004'],
        'en.wikipedia.org/wiki/FFP_(programming_language)',
    )
