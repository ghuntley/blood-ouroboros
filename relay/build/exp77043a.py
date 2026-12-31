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


def _escape_gt_str(s):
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
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'func main()\n    print "' + _escape_gt_str(left) + D + _escape_gt_str(right) + '";\nend\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'graphit77043': ['GraphIt', 'Graph DSL separating algorithm and schedule (element, func, vector, for, print) / Python WASI'],
}

wrap = {'graphit77043': emit}

tests = {
    'graphit77043': [
        (
            "const base : int = 10;\n"
            "func main()\n"
            "    var sum : int = 0;\n"
            "    for i in 1:5\n"
            "        sum += i;\n"
            "    end\n"
            "    print \"sum=\";\n"
            "    print base + sum;\n"
            "end\n",
            "sum=20",
        ),
        (
            "element Vertex end\n"
            "element Edge end\n"
            "const edges : edgeset{Edge}(Vertex,Vertex) = load(\"g.el\");\n"
            "const vertices : vertexset{Vertex} = edges.getVertices();\n"
            "const out_deg : vector{Vertex}(int) = edges.getOutDegrees();\n"
            "const rank : vector{Vertex}(int) = 0;\n"
            "func bump(src : Vertex, dst : Vertex)\n"
            "    rank[dst] += out_deg[src];\n"
            "end\n"
            "func show(v : Vertex)\n"
            "    print rank[v];\n"
            "    print \",\";\n"
            "end\n"
            "func main()\n"
            "    #s1# edges.apply(bump);\n"
            "    vertices.apply(show);\n"
            "end\n"
            "schedule:\n"
            "    program->configApplyDirection(\"s1\", \"SparsePush\");\n",
            "1,2,3,1,",
        ),
        (
            "func classify(n : int) -> r : string\n"
            "    if n < 0 then\n"
            "        return \"neg\";\n"
            "    elif n == 0 then\n"
            "        return \"zero\";\n"
            "    else\n"
            "        return \"pos\";\n"
            "    end\n"
            "end\n"
            "func main()\n"
            "    var k : int = -1;\n"
            "    while k <= 1 do\n"
            "        print classify(k);\n"
            "        print \" \";\n"
            "        k += 1;\n"
            "    end\n"
            "end\n",
            "neg zero pos ",
        ),
        (
            emit('A"B\\C\n__INSERT_TABLE__\tZ').replace(D, 'MID'),
            'A"B\\C\nMID\tZ',
        ),
    ],
}

bad = {
    'graphit77043': 'func main()\n    print "unterminated string;\nend\n',
}


def register(reg):
    reg(
        'graphit77043',
        'python',
        ['-B', '/tools/exp77043a.py', 'graphit77043'],
        tests['graphit77043'],
        'https://github.com/GraphIt-DSL/graphit',
    )
