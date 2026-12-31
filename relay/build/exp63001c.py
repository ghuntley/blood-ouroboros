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

def _escape_tcsp_str(s):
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
        parts.append('EMIT("' + _escape_tcsp_str(left[i:i+8192]) + '")')
    parts.append('EMIT("' + D + '")')
    for i in range(0, len(right), 8192):
        parts.append('EMIT("' + _escape_tcsp_str(right[i:i+8192]) + '")')
    prog = '; '.join(parts) + ';\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'tcsp63001': ['Timed CSP', 'Reed & Roscoe Timed CSP (WAIT, ->, [], |>, [| A |], SKIP, STOP) / CPython WASI'],
}

wrap = {'tcsp63001': emit}

tests = {
    'tcsp63001': [
        (
            'P = WAIT 3; req -> WAIT 2; ack -> SKIP;\nTRACE P\n',
            '@3:req @5:ack @5:SKIP',
        ),
        (
            'A = WAIT 4; ping -> SKIP;\nB = timeout -> SKIP;\nTRACE (A |> 2 B)\n',
            '@2:timeout @2:SKIP',
        ),
        (
            'P = a -> WAIT 2; sync -> SKIP;\nQ = WAIT 5; sync -> b -> SKIP;\nTRACE (P [| {sync} |] Q)\n',
            '@0:a @5:sync @5:b @5:SKIP',
        ),
    ],
}

bad = {
    'tcsp63001': 'TRACE UNDEFINED_PROC\n',
}

def register(reg):
    reg(
        'tcsp63001',
        'python',
        ['-B', '/tools/exp63001c.py', 'tcsp63001'],
        tests['tcsp63001'],
        'pldb.io/concepts/timed-csp.html',
    )
