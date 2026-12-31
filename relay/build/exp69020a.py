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

def _escape_mel_str(s):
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
        stmts.append('print("' + _escape_mel_str(left[i:i+8192]) + '");')
    stmts.append('print("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('print("' + _escape_mel_str(right[i:i+8192]) + '");')
    prog = '\n'.join(stmts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'maya69020': ['Maya Embedded Language', 'Autodesk Maya MEL scripting language (proc/global proc, $vars, vectors <<x,y,z>>, for..in, print) / QuickJS WASI'],
}

wrap = {'maya69020': emit}

tests = {
    'maya69020': [
        (
            'global proc int fact(int $n) {\n  if ($n <= 1) return 1;\n  return $n * fact($n - 1);\n}\nprint(fact(6) + "\\n");\n',
            '720\n',
        ),
        (
            'int $nums[] = {2, 4, 6, 8};\nint $sum = 0;\nint $x;\nfor ($x in $nums) {\n  $sum += $x * $x;\n}\nprint("sum=" + $sum);\n',
            'sum=120',
        ),
        (
            'vector $a = <<1, 2, 3>>;\nvector $b = <<4, 5, 6>>;\nfloat $d = dot($a, $b);\nprint("dot=" + $d + ",z=" + $b.z);\n',
            'dot=32,z=6',
        ),
    ],
}

bad = {
    'maya69020': 'print($undeclaredVar);\n',
}

def register(reg):
    reg(
        'maya69020',
        'qjs',
        ['--std', '--script', '/tools/exp69020a_maya69020.js'],
        tests['maya69020'],
        'pldb.io/concepts/maya.html',
    )
