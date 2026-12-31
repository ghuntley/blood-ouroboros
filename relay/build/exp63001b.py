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

def _escape_struql_str(s):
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
        parts.append('"' + _escape_struql_str(left[i:i+8192]) + '"')
    parts.append('"' + D + '"')
    for i in range(0, len(right), 8192):
        parts.append('"' + _escape_struql_str(right[i:i+8192]) + '"')
    prog = (
        'CREATE Out(0)\n'
        'LINK Out(0) -> "text" -> (' + ' + '.join(parts) + ')\n'
        'COLLECT Out(0) -> "text"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'struql63001': ['StruQL', 'Strudel StruQL graph query & restructuring (GRAPH, WHERE, CREATE, LINK, COLLECT) / QuickJS WASI'],
}

wrap = {'struql63001': emit}

tests = {
    'struql63001': [
        (
            'GRAPH {\n  Biblio("b1");\n  b1 -> "paper" -> "p1";\n  p1 -> "author" -> "Ada";\n  p1 -> "title" -> "Notes";\n}\nWHERE Biblio(X), X -> _ -> P, P -> "author" -> A, P -> L -> V, L in {"title"}\nCREATE HomePage(A), PubPage(P)\nLINK HomePage(A) -> "pub" -> PubPage(P), PubPage(P) -> L -> V\n',
            'HomePage(Ada) -> pub -> PubPage(p1)\nPubPage(p1) -> title -> Notes',
        ),
        (
            'GRAPH {\n  Root("n0");\n  n0 -> "next" -> "n1";\n  n1 -> "next" -> "n2";\n}\nWHERE Root(R), R -> "next"* -> T, T != "n0"\nCREATE Reach(0)\nLINK Reach(0) -> "node" -> T\n',
            'Reach(0) -> node -> n1\nReach(0) -> node -> n2',
        ),
        (
            'CREATE Page(1)\nLINK Page(1) -> "body" -> ("Stru" + "QL")\nCOLLECT Page(1) -> "body"\n',
            'StruQL',
        ),
    ],
}

bad = {
    'struql63001': 'LINK UnboundVar -> "k" -> "v"\n',
}

def register(reg):
    reg(
        'struql63001',
        'qjs',
        ['--std', '--script', '/tools/exp63001b_struql63001.js'],
        tests['struql63001'],
        'www.usenix.org/legacy/events/dsl99/full_papers/fernandez/fernandez.pdf',
    )
