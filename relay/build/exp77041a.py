D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_gala_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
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
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = [
        'package main\n\n',
        'import "fmt"\n\n',
        'func main() {\n',
    ]
    if left:
        lines.append('    fmt.Print("' + _escape_gala_str(left) + '")\n')
    lines.append('    fmt.Print("' + D + '")\n')
    if right:
        lines.append('    fmt.Print("' + _escape_gala_str(right) + '")\n')
    lines.append('}\n')
    prog = ''.join(lines)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'gala77041': [
        'GALA',
        'Maksim Martianov GALA functional-first Go-interop language (sealed type, match, val, func, ListOf, f-strings) / QuickJS WASI',
    ],
}

wrap = {'gala77041': emit}

tests = {
    'gala77041': [
        (
            'package main\n\n'
            'import . "martianoff/gala/collection_immutable"\n\n'
            'sealed type Shape {\n'
            '    case Circle(Radius float64)\n'
            '    case Rectangle(Width float64, Height float64)\n'
            '}\n\n'
            'func area(s Shape) float64 = s match {\n'
            '    case Circle(r)       => 3.14159 * r * r\n'
            '    case Rectangle(w, h) => w * h\n'
            '}\n\n'
            'func main() {\n'
            '    val shapes = ListOf(Circle(1.0), Rectangle(2.0, 3.0))\n'
            '    shapes.ForEach((s) => Println(f"area: ${area(s)}%.2f"))\n'
            '}\n',
            'area: 3.14\narea: 6.00\n',
        ),
        (
            'package main\n\n'
            'sealed type Expr {\n'
            '    case Num(Value int)\n'
            '    case Add(Left Expr, Right Expr)\n'
            '    case Mul(Left Expr, Right Expr)\n'
            '}\n\n'
            'func eval(e Expr) int = e match {\n'
            '    case Num(v)    => v\n'
            '    case Add(l, r) => eval(l) + eval(r)\n'
            '    case Mul(l, r) => eval(l) * eval(r)\n'
            '}\n\n'
            'func fact(n int) int = if (n <= 1) 1 else n * fact(n - 1)\n\n'
            'func main() {\n'
            '    val expr = Add(Mul(Num(3), Num(4)), Num(fact(5)))\n'
            '    Println(f"res=${eval(expr)}%d")\n'
            '}\n',
            'res=132\n',
        ),
        (
            'package main\n\n'
            'import (\n'
            '    "fmt"\n'
            '    . "martianoff/gala/collection_immutable"\n'
            ')\n\n'
            'sealed type OptionInt {\n'
            '    case SomeInt(Val int)\n'
            '    case NoneInt()\n'
            '}\n\n'
            'func safeDiv(a int, b int) OptionInt = if (b == 0) NoneInt() else SomeInt(a / b)\n\n'
            'func describe(o OptionInt) string = o match {\n'
            '    case SomeInt(v) => f"ok:${v}%d"\n'
            '    case NoneInt()  => "err"\n'
            '}\n\n'
            'func main() {\n'
            '    val nums = ListOf(1, 2, 3, 4, 5, 6)\n'
            '    val sumSq = nums.Filter((x) => x % 2 == 0).Map((x) => x * x).FoldLeft(0, (a, b) => a + b)\n'
            '    fmt.Print(f"sumSq=${sumSq}%d;")\n'
            '    fmt.Print(describe(safeDiv(42, 6)))\n'
            '    fmt.Print(";")\n'
            '    Println(describe(safeDiv(1, 0)))\n'
            '}\n',
            'sumSq=56;ok:7;err\n',
        ),
    ],
}

bad = {
    'gala77041': (
        'package main\n\n'
        'sealed type Color {\n'
        '    case Red()\n'
        '    case Blue()\n'
        '}\n\n'
        'func code(c Color) int = c match {\n'
        '    case Red() => 1\n'
        '}\n\n'
        'func main() {\n'
        '    Println(code(Blue()))\n'
        '}\n'
    ),
}


def register(reg):
    reg(
        'gala77041',
        'qjs',
        ['--std', '--script', '/tools/exp77041a_gala77041.js'],
        tests['gala77041'],
        'https://github.com/martianoff/gala',
    )
