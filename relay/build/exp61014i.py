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

def _emit_chunk(s):
    cmds = []
    buf = []
    def flush():
        if buf:
            txt = ''.join(buf).replace("'", "''")
            cmds.append("Container output write: '" + txt + "'.")
            buf.clear()
    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush()
            cmds.append('Container output nl.')
        elif 32 <= o <= 126:
            buf.append(ch)
            if len(buf) >= 8192:
                flush()
        else:
            flush()
            cmds.append('Container output write: (Character code: %d).' % o)
    flush()
    return '\n'.join(cmds)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = [_emit_chunk(left), "Container output write: '" + D + "'.", _emit_chunk(right)]
    prog = '\n'.join(p for p in parts if p) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'kew61014': ['kew', 'Duncan Pierce Kew minimalist object/block message-passing language / CPython WASI'],
}

wrap = {'kew61014': emit}

tests = {
    'kew61014': [
        (
            "\"Kew block and variable test\"\nVariable new: :Sum.\nSum set: 0.\nVariable new: :I.\nI set: 1.\n[ (I get) <= 5 ] whileTrue: [\n  Sum set: ((Sum get) + (I get)).\n  I set: ((I get) + 1).\n].\nContainer output write: (Sum get).\n",
            '15',
        ),
        (
            "Variable new: :Sq.\nSq set: [ :x | ^(x * x) ].\nContainer output writeln: ((Sq get) value: 7).\n",
            '49\n',
        ),
        (
            "(3 < 5) ifTrue: [ Container output write: 'yes' ] ifFalse: [ Container output write: 'no' ].\n",
            'yes',
        ),
    ],
}

bad = {
    'kew61014': 'UnknownReceiver unknownMessage.\n',
}

def register(reg):
    reg(
        'kew61014',
        'python',
        ['-B', '/tools/exp61014i.py', 'kew61014'],
        tests['kew61014'],
        'pldb.io/concepts/kew.html',
    )
