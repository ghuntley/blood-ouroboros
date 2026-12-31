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

def _escape_nlp_str(s):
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
        stmts.append('  print("' + _escape_nlp_str(left[i:i+8192]) + '");')
    stmts.append('  print("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('  print("' + _escape_nlp_str(right[i:i+8192]) + '");')
    prog = '@CODE\n' + '\n'.join(stmts) + '\n@@\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'nlp64016': ['NLP++', 'VisualText NLP++ rule-based parse-tree pass language (@CODE, @NODES, @RULES, @POST, G/N/S) / CPython WASI'],
}

wrap = {'nlp64016': emit}

tests = {
    'nlp64016': [
        (
            '@TEXT Ada Lovelace wrote 42 notes @@\n@CODE G("hits") = 0; @@\n@NODES _ROOT @@\n@POST G("hits") = G("hits") + 1; single(); @@\n@RULES\n_person <- _xALPHA _xALPHA\n@@\n@FIN\ncstdout() << G("hits") << ":" << findnodes("_person");\n@@\n',
            '1:Ada Lovelace',
        ),
        (
            '@TEXT hello world 100 @@\n@NODES _ROOT @@\n@POST G("num") = N("$text", 1); noop(); @@\n@RULES\n_val <- _xNUM\n@@\n@FIN\nprint("num=" + G("num"));\n@@\n',
            'num=100',
        ),
        (
            '@CODE\nG("i") = 1;\nG("sum") = 0;\nwhile (G("i") <= 5) {\n  G("sum") = G("sum") + G("i");\n  G("i") = G("i") + 1;\n}\nprintln(G("sum"));\n@@\n',
            '15\n',
        ),
    ],
}

bad = {
    'nlp64016': '@CODE\nunknown_fn(1);\n@@\n',
}

def register(reg):
    reg(
        'nlp64016',
        'python',
        ['-B', '/tools/exp64016g.py', 'nlp64016'],
        tests['nlp64016'],
        'pldb.io/concepts/nlp-plus-plus.html',
    )
