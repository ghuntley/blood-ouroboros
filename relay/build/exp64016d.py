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

def _escape_nl_str(s):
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
    lines = ['to main']
    for i in range(0, len(left), 8192):
        lines.append('  output-write "' + _escape_nl_str(left[i:i+8192]) + '"')
    lines.append('  output-write "' + D + '"')
    for i in range(0, len(right), 8192):
        lines.append('  output-write "' + _escape_nl_str(right[i:i+8192]) + '"')
    lines.append('end\n')
    prog = '\n'.join(lines)
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'netlogo64016': ['NetLogo', 'Northwestern NetLogo multi-agent modeling dialect (to/to-report, create-turtles, ask turtles, of, foreach) / CPython WASI'],
}

wrap = {'netlogo64016': emit}

tests = {
    'netlogo64016': [
        (
            'to setup\n  clear-all\n  create-turtles 4 [\n    setxy who (who * 10)\n  ]\n  print count turtles\n  print sum [ycor] of turtles\nend\n',
            '4\n60\n',
        ),
        (
            'to-report fact [n]\n  ifelse n <= 1 [ report 1 ] [ report n * fact (n - 1) ]\nend\nto main\n  print fact 6\nend\n',
            '720\n',
        ),
        (
            'to main\n  let acc 0\n  foreach [2 4 6 8] [ x -> set acc acc + x ]\n  output-write (word "sum=" acc)\nend\n',
            'sum=20',
        ),
    ],
}

bad = {
    'netlogo64016': 'to main\n  print undeclared_reporter\nend\n',
}

def register(reg):
    reg(
        'netlogo64016',
        'python',
        ['-B', '/tools/exp64016d.py', 'netlogo64016'],
        tests['netlogo64016'],
        'pldb.io/concepts/netlogo.html',
    )
