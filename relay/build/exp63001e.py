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

def _escape_xk_str(s):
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
        stmts.append('    print("' + _escape_xk_str(left[i:i+8192]) + '");')
    stmts.append('    print("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('    print("' + _escape_xk_str(right[i:i+8192]) + '");')
    prog = 'nodes\n  relay :: begin\n' + '\n'.join(stmts) + '\n  end\nendnodes\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'xklaim63001': ['X-KLAIM', 'Bettini & De Nicola X-KLAIM tuple-space coordination (nodes, rec, out/in/read/eval @loc) / CPython WASI'],
}

wrap = {'xklaim63001': emit}

tests = {
    'xklaim63001': [
        (
            'rec Sender[dest : loc, msg : str] begin\n  out("msg", msg)@dest;\nend\nnodes\n  client :: begin\n    eval(Sender(server, "hello"))@self;\n  end\n  server :: declare var txt : str; begin\n    in("msg", !txt)@self;\n    print(txt);\n  end\nendnodes\n',
            'hello',
        ),
        (
            'rec Worker[home : loc] begin\n  declare var x : int;\n  in("job", !x)@self;\n  out("res", x * x)@home;\nend\nnodes\n  master :: declare var ans : int; begin\n    out("job", 7)@worker;\n    eval(Worker(self))@worker;\n    in("res", !ans)@self;\n    print(ans);\n  end\n  worker :: begin\n  end\nendnodes\n',
            '49',
        ),
        (
            'nodes\n  store :: { ("pi", 314) } declare var v : int; begin\n    read("pi", !v)@self;\n    in("pi", !v)@self;\n    print(v);\n  end\nendnodes\n',
            '314',
        ),
    ],
}

bad = {
    'xklaim63001': 'nodes\n  solo :: declare var x : int; begin\n    in("missing", !x)@self;\n  end\nendnodes\n',
}

def register(reg):
    reg(
        'xklaim63001',
        'python',
        ['-B', '/tools/exp63001e.py', 'xklaim63001'],
        tests['xklaim63001'],
        'pldb.io/concepts/x-klaim.html',
    )
