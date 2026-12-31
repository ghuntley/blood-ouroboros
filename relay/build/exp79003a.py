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

def _escape_dq_safe(s, concat_op):
    out = ['"']
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127:
            out.append('" ' + concat_op + ' "\\x%02x" ' % o + concat_op + ' "')
        else:
            out.append(c)
    out.append('"')
    return ''.join(out)

def _escape_dq_lisp(s):
    out = ['"']
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127:
            out.append('" "\\x%02x" "' % o)
        else:
            out.append(c)
    out.append('"')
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

def emit_fut(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    expr = _escape_dq_safe(left, '+') + ' + "' + D + '" + ' + _escape_dq_safe(right, '+')
    prog = (
        "public class TableRelay\n"
        "{\n"
        "    public static void Main()\n"
        "    {\n"
        "        Console.Write(" + expr + ");\n"
        "    }\n"
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res

def emit_stoffel(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    expr = _escape_dq_safe(left, '+') + ' + "' + D + '" + ' + _escape_dq_safe(right, '+')
    prog = (
        "def main() -> int64:\n"
        "  print(" + expr + ")\n"
        "  return 0\n"
    )
    res = Source(prog)
    res.raw = raw
    return res

def emit_cadregalisp(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    l_lit = _escape_dq_lisp(left)
    r_lit = _escape_dq_lisp(right)
    prog = '(display (string-append ' + l_lit + ' "' + D + '" ' + r_lit + '))\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'fut79003': ['fut', 'Fusion C#-like statically typed transpiled OOP language (class, public static, Console.Write, string, arithmetic, loops) / QuickJS WASI'],
    'stoffel79003': ['stoffel', 'StoffelLang (.stfl) Python-flavored statically typed MPC language (def, var, secret int64, Share, open, print) / QuickJS WASI'],
    'cadregalisp79003': ['CadregaLisp', 'Brianzolo-dialect Lisp/Scheme (ciapa, ciapa-che!, e/men/per/divis/modul, stess/minur/magiur, lacc=?, #e vera, display) / QuickJS WASI'],
}

wrap = {
    'fut79003': emit_fut,
    'stoffel79003': emit_stoffel,
    'cadregalisp79003': emit_cadregalisp,
}

tests = {
    'fut79003': [
        (
            'public class HelloFu\n'
            '{\n'
            '    public static string GetMessage()\n'
            '    {\n'
            '        return "Hello, world!";\n'
            '    }\n'
            '    public static void Main()\n'
            '    {\n'
            '        Console.WriteLine(GetMessage());\n'
            '    }\n'
            '}\n',
            'Hello, world!\n',
        ),
        (
            'public class MathDemo\n'
            '{\n'
            '    public static int Fact(int n)\n'
            '    {\n'
            '        int acc = 1;\n'
            '        for (int i = 2; i <= n; i++)\n'
            '        {\n'
            '            acc *= i;\n'
            '        }\n'
            '        return acc;\n'
            '    }\n'
            '    public static void Main()\n'
            '    {\n'
            '        int r = Fact(5);\n'
            '        Console.Write($"5! = {r}");\n'
            '    }\n'
            '}\n',
            '5! = 120',
        ),
        (
            'public class LogicFlow\n'
            '{\n'
            '    public static void Main()\n'
            '    {\n'
            '        string s = "Fusion";\n'
            '        if (s.Length == 6 && s.Contains("si"))\n'
            '            Console.WriteLine(s.Substring(0, 3));\n'
            '        else\n'
            '            Console.WriteLine("nope");\n'
            '    }\n'
            '}\n',
            'Fus\n',
        ),
    ],
    'stoffel79003': [
        (
            'def add_secret(a: secret int64, b: secret int64) -> secret int64:\n'
            '  return a + b\n\n'
            'def main() -> int64:\n'
            '  var x: secret int64 = Share.from_clear(40)\n'
            '  var y: secret int64 = Share.from_clear(2)\n'
            '  var sum: secret int64 = add_secret(x, y)\n'
            '  var clear: int64 = sum.open()\n'
            '  println(clear)\n'
            '  return clear\n',
            '42\n',
        ),
        (
            'def fib(n: int64) -> int64:\n'
            '  if n <= 1:\n'
            '    return n\n'
            '  var a: int64 = 0\n'
            '  var b: int64 = 1\n'
            '  for i in range(2, n + 1):\n'
            '    var nxt: int64 = a + b\n'
            '    a = b\n'
            '    b = nxt\n'
            '  return b\n\n'
            'def main() -> int64:\n'
            '  print("fib(8)=")\n'
            '  print(fib(8))\n'
            '  return 0\n',
            'fib(8)=21',
        ),
        (
            'def main() -> int64:\n'
            '  var xs: int64[] = [3, 5]\n'
            '  array_push(xs, 7)\n'
            '  var total: int64 = 0\n'
            '  for v in xs:\n'
            '    total += v\n'
            '  println(array_length(xs), total)\n'
            '  return 0\n',
            '3 15\n',
        ),
    ],
    'cadregalisp79003': [
        (
            '(ciapa x 5)\n'
            '(+ x 10)\n'
            '(ciapa-che! x 10)\n'
            '(= x 5)\n',
            '15\n#è minga vera\n',
        ),
        (
            '(ciapa (quadr n) (per n n))\n'
            '(ciapa a 7)\n'
            '(ciapa b 3)\n'
            '(e (quadr b) (modul a b))\n'
            '(quindi (magiur a b) (minga-istess a b))\n'
            'fèrmes\n'
            '(display "ignored")\n',
            '10\n#è vera\n',
        ),
        (
            '(if (lacc=? "cadrega" "cadrega")\n'
            '  (display (string-append "ok:" (if (lacc<? "a" "b") "yes" "no")))\n'
            '  (display "bad"))\n',
            'ok:yes',
        ),
    ],
}

bad = {
    'fut79003': 'public class Bad { public static void Main() { Console.Write(missing_var); } }\n',
    'stoffel79003': 'def main() -> int64:\n  var s: secret int64 = Share.from_clear(7)\n  print(s)\n  return 0\n',
    'cadregalisp79003': '(ciapa x 5)\n(ciapa-che! missing 9)\n',
}

def register(reg):
    reg(
        'fut79003',
        'qjs',
        ['--std', '--script', '/tools/exp79003a_fut79003.js'],
        tests['fut79003'],
        'github.com/fusionlanguage/fut',
    )
    reg(
        'stoffel79003',
        'qjs',
        ['--std', '--script', '/tools/exp79003a_stoffel79003.js'],
        tests['stoffel79003'],
        'github.com/Stoffel-Labs/stoffel',
    )
    reg(
        'cadregalisp79003',
        'qjs',
        ['--std', '--script', '/tools/exp79003a_cadregalisp79003.js'],
        tests['cadregalisp79003'],
        'github.com/micheleriva/CadregaLisp',
    )
