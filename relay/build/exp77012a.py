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

def _escape_tsar_str(s):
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

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _escape_tsar_str(left) + D + _escape_tsar_str(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'tsar77012': ['tsar', 'Dynamically typed Rust/Python-inspired language (use, fn/=>/|..|, impl/new, if/while/for, prelude) / QuickJS WASI'],
}

wrap = {'tsar77012': emit}

tests = {
    'tsar77012': [
        (
            "fn odd(n) => n % 2;\n"
            "fn collatz(n) {\n"
            "    if odd(n) { 3 * n + 1 }\n"
            "    else { n / 2 }\n"
            "}\n"
            "n = 6\n"
            "while n isnt 1 {\n"
            "    print(core::string::fmt(n) + \",\");\n"
            "    n = collatz(n);\n"
            "}\n"
            "println(n);\n",
            "6,3,10,5,16,8,4,2,1\n",
        ),
        (
            "use core::string::fmt;\n"
            "use core::math::{abs, pow};\n"
            "fn increment(n) => n + 1;\n"
            "fn is_even(n) => (n % 2) is 0;\n"
            "xs = map([1, 2, 3, 4], increment);\n"
            "evens = filter(xs, is_even);\n"
            "total = reduce(evens, add, 0);\n"
            "fact = reduce(range(1, 6), mul, 1);\n"
            "for idx, elem in reverse(range(1, 4)) {\n"
            "    println(fmt(idx) + \":\" + fmt(elem));\n"
            "}\n"
            "f = |a, b| { a * 10 + b };\n"
            "println(fmt(total) + \"/\" + fmt(fact) + \"/\" + fmt(f(abs(-4), pow(2, 3))));\n",
            "0:3\n1:2\n2:1\n6/120/48\n",
        ),
        (
            "impl Point {\n"
            "    fn new(self, x, y) {\n"
            "        self.x = x;\n"
            "        self.y = y;\n"
            "        self\n"
            "    }\n"
            "    fn goto(self, x, y) {\n"
            "        self.x = x;\n"
            "        self.y = y;\n"
            "    }\n"
            "}\n"
            "impl List {\n"
            "    fn new(self) { self.items = []; self }\n"
            "    fn push(self, item) { self.items = push(self.items, item); }\n"
            "    fn pop(self) { self.items = pop(self.items); }\n"
            "}\n"
            "p = new(Point, 5, 6);\n"
            "p.goto(9, 12);\n"
            "l = new(List);\n"
            "l.push(42);\n"
            "l.push(99);\n"
            "println(p[\"x\"]);\n"
            "println(p.y);\n"
            "println(l.pop());\n"
            "println(push([1], 2) is [1, 2]);\n",
            "9\n12\n99\ntrue\n",
        ),
        (
            "// line comment\n"
            "/* block\n"
            "   comment */\n"
            "arr = list(3, \"a\", \"b\", \"c\");\n"
            "print(len(\"tsar\"));\n"
            "print(\":\" + arr[1] + \":\");\n"
            "println(len(arr));\n",
            "4:b:3\n",
        ),
    ],
}

bad = {
    'tsar77012': "use core::math::*;\nprintln(\"bad\");\n",
}

def register(reg):
    reg(
        'tsar77012',
        'qjs',
        ['--std', '--script', '/tools/exp77012a_tsar77012.js'],
        tests['tsar77012'],
        'github.com/adam-mcdaniel/tsar',
    )
