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

def _escape_tosh_str(s):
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
    stmts = ['when flag clicked']
    for i in range(0, len(left), 8192):
        stmts.append('  say "' + _escape_tosh_str(left[i:i+8192]) + '"')
    stmts.append('  say "' + D + '"')
    for i in range(0, len(right), 8192):
        stmts.append('  say "' + _escape_tosh_str(right[i:i+8192]) + '"')
    prog = '\n'.join(stmts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'tosh64016': ['Tosh', 'Tim Radvan Tosh text-based Scratch language (when flag clicked, define, set/change, repeat, if/then/else, say) / QuickJS WASI'],
}

wrap = {'tosh64016': emit}

tests = {
    'tosh64016': [
        (
            'when flag clicked\n  set sum to 0\n  set i to 1\n  repeat 5\n    change sum by (i * i)\n    change i by 1\n  end\n  say (join "sum=" sum)\n',
            'sum=55',
        ),
        (
            'when flag clicked\n  step 6\n\ndefine step [n]\n  if (n > 1) then\n    say "ok"\n  else\n    say "small"\n  end\n',
            'ok',
        ),
        (
            'when flag clicked\n  add "A" to items\n  add "B" to items\n  broadcast "go"\n\nwhen I receive "go"\n  say (item 2 of items)\n',
            'B',
        ),
    ],
}

bad = {
    'tosh64016': 'when flag clicked\n  say undeclared_var\n',
}

def register(reg):
    reg(
        'tosh64016',
        'qjs',
        ['--std', '--script', '/tools/exp64016h_tosh64016.js'],
        tests['tosh64016'],
        'pldb.io/concepts/tosh.html',
    )
