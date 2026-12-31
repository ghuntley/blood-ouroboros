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

def _escape_dyvil_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '$': out.append('\\$')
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
        stmts.append('    print("' + _escape_dyvil_str(left[i:i+8192]) + '");')
    stmts.append('    print("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('    print("' + _escape_dyvil_str(right[i:i+8192]) + '");')
    prog = 'class Main {\n  static func main(args: [String]) {\n' + '\n'.join(stmts) + '\n  }\n}\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'dyvil64016': ['Dyvil', 'Dyvil JVM multi-paradigm language (class, static func main, let/var, $interp, for..range) / QuickJS WASI'],
}

wrap = {'dyvil64016': emit}

tests = {
    'dyvil64016': [
        (
            'class Person(let name: String, let age: int) {\n  func greet() = "Hello $name (${age})"\n}\nclass App {\n  static func main(args: [String]) {\n    let p = new Person("Ada", 36)\n    print(p.greet())\n  }\n}\n',
            'Hello Ada (36)',
        ),
        (
            'func fact(n: int) -> int {\n  if (n <= 1) return 1\n  return n * fact(n - 1)\n}\nclass App {\n  static func main(args: [String]) {\n    print(fact(6))\n  }\n}\n',
            '720',
        ),
        (
            'class App {\n  static func main(args: [String]) {\n    var acc = 0\n    for (i <- 1..5) {\n      acc = acc + i * i\n    }\n    print(acc)\n  }\n}\n',
            '55',
        ),
    ],
}

bad = {
    'dyvil64016': 'class App { static func main(args: [String]) { print(unknownVar) } }\n',
}

def register(reg):
    reg(
        'dyvil64016',
        'qjs',
        ['--std', '--script', '/tools/exp64016b_dyvil64016.js'],
        tests['dyvil64016'],
        'github.com/dyvil/dyvil',
    )
