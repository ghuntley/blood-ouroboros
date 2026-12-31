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


def _escape_am_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '{': out.append('\\x7b')
        elif c == '}': out.append('\\x7d')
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
    if left:
        stmts.append('        Console.Write("' + _escape_am_str(left) + '")')
    stmts.append('        Console.Write("""' + D + '""")')
    if right:
        stmts.append('        Console.Write("' + _escape_am_str(right) + '")')
    prog = (
        'namespace App\n'
        'import Amalgame.IO\n\n'
        'public class Program {\n'
        '    public static void Main(string[] args) {\n'
        + '\n'.join(stmts) + '\n'
        '    }\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'amalgame79041': ['Amalgame', 'Amalgame statically-typed class/enum/match/comprehension language (namespace, class, enum, guard, match, ?., ??, list comprehensions) / QuickJS WASI'],
}

wrap = {'amalgame79041': emit}

tests = {
    'amalgame79041': [
        (
            'namespace App\nimport Amalgame.IO\n\n'
            'public class Greeter {\n'
            '    public Name: string\n'
            '    public Greeter(string name) {\n'
            '        this.Name = name\n'
            '    }\n'
            '    public string Hello() {\n'
            '        guard String.Length(this.Name) > 0 else { return "Hello, stranger!" }\n'
            '        return "Hello, {this.Name}!"\n'
            '    }\n'
            '}\n\n'
            'public class Program {\n'
            '    public static void Main(string[] args) {\n'
            '        let g1 = Greeter("Amalgame")\n'
            '        let g2 = Greeter("")\n'
            '        Console.WriteLine(g1.Hello())\n'
            '        Console.WriteLine(g2.Hello())\n'
            '    }\n'
            '}\n',
            'Hello, Amalgame!\nHello, stranger!\n',
        ),
        (
            'namespace App\nimport Amalgame.IO\n\n'
            'public enum Shape {\n'
            '    Circle(int)\n'
            '    Rect(int, int)\n'
            '}\n\n'
            'public class Program {\n'
            '    public static void Main(string[] args) {\n'
            '        let n = 42\n'
            '        let bucket = match n {\n'
            '            0          => "zero"\n'
            '            x if x < 0 => "negative"\n'
            '            1..9       => "small"\n'
            '            10..99     => "medium"\n'
            '            _          => "large"\n'
            '        }\n'
            '        Console.WriteLine(bucket)\n'
            '        let squares = [i * i for i in 0..9 if i % 2 == 0]\n'
            '        Console.WriteLine(String.FromInt(squares.Count()))\n'
            '        let (q, r) = Program.DivMod(17, 5)\n'
            '        Console.WriteLine("{String.FromInt(q)} rem {String.FromInt(r)}")\n'
            '        let s = Shape.Circle(5)\n'
            '        match s {\n'
            '            Circle(rad) => Console.WriteLine("r={String.FromInt(rad)}")\n'
            '            Rect(w, h)  => Console.WriteLine("rect")\n'
            '        }\n'
            '        let maybe: Shape? = null\n'
            '        let label = maybe?.Variant ?? "no shape"\n'
            '        Console.WriteLine(label)\n'
            '    }\n'
            '    public static (int, int) DivMod(int a, int b) {\n'
            '        return (a / b, a % b)\n'
            '    }\n'
            '}\n',
            'medium\n5\n3 rem 2\nr=5\nno shape\n',
        ),
        (
            'namespace App\nimport Amalgame.IO\n\n'
            'public class Program {\n'
            '    public static int DoublePlus(int x, int k) {\n'
            '        return x * 2 + k\n'
            '    }\n'
            '    public static void Main(string[] args) {\n'
            '        let xs = [1, 2, 3, 4, 5]\n'
            '        let ys = xs.Filter(x => x > 2).Map(x => x * 10)\n'
            '        var acc = ys.Reduce(0, (a, b) => a + b)\n'
            '        let piped = acc |> Program.DoublePlus(5)\n'
            '        Console.WriteLine(String.FromInt(piped))\n'
            '    }\n'
            '}\n',
            '245\n',
        ),
    ],
}

bad = {
    'amalgame79041': (
        'namespace App\nimport Amalgame.IO\n\n'
        'public class Program {\n'
        '    public static void Main(string[] args) {\n'
        '        Console.WriteLine(undefinedSymbol)\n'
        '    }\n'
        '}\n'
    ),
}


def register(reg):
    reg(
        'amalgame79041',
        'qjs',
        ['--std', '--script', '/tools/exp79041a_amalgame79041.js'],
        tests['amalgame79041'],
        'https://github.com/amalgame-lang/Amalgame',
    )
