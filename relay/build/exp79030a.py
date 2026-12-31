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
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _esc_dq(s, escape_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif escape_dollar and c == '$':
            out.append('\\$')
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


def emit_kompilierer(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    prog = (
        'Binde "Duden/Ausgabe" ein.\n'
        f'Schreibe "{_esc_dq(a)}{D}{_esc_dq(b)}".\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_zscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    prog = (
        'func main() : void {\n'
        f'  print("{_esc_dq(a)}{D}{_esc_dq(b)}");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_sydrogen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    prog = (
        'Open Nunction Main() {\n'
        f'  Print("{_esc_dq(a)}{D}{_esc_dq(b)}");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_arimo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    prog = (
        'package relay;\n'
        'public class Application {\n'
        '    public static main() : Void {\n'
        f'        IO.print("{_esc_dq(a, True)}{D}{_esc_dq(b, True)}");\n'
        '    }\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_synthtax(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    prog = (
        'int main() {\n'
        f'  print "{_esc_dq(a)}{D}{_esc_dq(b)}";\n'
        '  return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'kompilierer79030': [
        'Kompilierer',
        'DDP (Die Deutsche Programmiersprache) statically-typed German imperative language (Binde, Schreibe, Wenn/Sonst, Solange, indentation blocks) / QuickJS WASI',
    ],
    'zscript79030': [
        'ZScript',
        'C-style statically-typed game scripting language with type inference, closures, and functions (func, var, for, return) / QuickJS WASI',
    ],
    'sydrogen79030': [
        'Sydrogen',
        'Statically-typed C-style systems language (Open Nunction Main, Int/Bool/String, \\V interpolation, While/If/Stop) / QuickJS WASI',
    ],
    'arimo79030': [
        'arimo',
        'Statically-typed OOP/systems language with built-in null safety (?, ??, ?.), pattern matching, defer, and enums / QuickJS WASI',
    ],
    'synthtax79030': [
        'Synthtax',
        'Typed imperative music/DSP language with Osc/ADSR synthesis primitives, oscillator arithmetic, and @header blocks / QuickJS WASI',
    ],
}

wrap = {
    'kompilierer79030': emit_kompilierer,
    'zscript79030': emit_zscript,
    'sydrogen79030': emit_sydrogen,
    'arimo79030': emit_arimo,
    'synthtax79030': emit_synthtax,
}

tests = {
    'kompilierer79030': [
        (
            'Binde "Duden/Ausgabe" ein.\n'
            '[Kommentar in DDP]\n'
            'Der Text gruss ist "Hallo DDP!".\n'
            'Schreibe gruss.\n',
            'Hallo DDP!',
        ),
        (
            'Binde "Duden/Ausgabe" ein.\n'
            'Die Zahl summe ist 0.\n'
            'Fuer jede Zahl i von 1 bis 5, mache:\n'
            '    Speichere summe plus i in summe.\n'
            'Wenn summe gleich 15, dann:\n'
            '    Schreibe "ok:".\n'
            'Sonst:\n'
            '    Schreibe "err:".\n'
            'Schreibe summe.\n',
            'ok:15',
        ),
        (
            'Binde "Duden/Ausgabe" ein.\n'
            'Die Funktion verdopple mit dem Parameter x vom Typ Zahl, gibt Zahl zurueck, macht:\n'
            '    Gib x mal 2 zurueck.\n'
            'Die Zahlenliste xs ist eine Liste, die aus 3, 7, 11 besteht.\n'
            'Schreibe verdopple(xs an der Stelle 2).\n',
            '14',
        ),
    ],
    'zscript79030': [
        (
            'func fib(n:int) : int {\n'
            '  if (n <= 0) return 0;\n'
            '  if (n == 1) return 1;\n'
            '  return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'func main() : void {\n'
            '  println("fib=" + fib(7));\n'
            '}\n',
            'fib=13\n',
        ),
        (
            'func fibIter(n:int) : int {\n'
            '  if (n == 0) return 0;\n'
            '  if (n == 1) return 1;\n'
            '  var prevPrev = 0;\n'
            '  var prev = 1;\n'
            '  var result = 0;\n'
            '  for (var i = 2; i <= n; i++) {\n'
            '    result = prev + prevPrev;\n'
            '    prevPrev = prev;\n'
            '    prev = result;\n'
            '  }\n'
            '  return result;\n'
            '}\n'
            'func main() : void {\n'
            '  print(fibIter(10));\n'
            '}\n',
            '55',
        ),
        (
            'func makeAdder(base:int) : int {\n'
            '  var f = func(x:int) : int { return base + x; };\n'
            '  return f(9);\n'
            '}\n'
            'func main() : void {\n'
            '  print("sum=" + makeAdder(33));\n'
            '}\n',
            'sum=42',
        ),
    ],
    'sydrogen79030': [
        (
            'Open Nunction Main() {\n'
            '  Bool IsOpen = true;\n'
            '  Boolean IsClosed = false;\n'
            '  Print(IsOpen);\n'
            '  Print(":");\n'
            '  Print(IsClosed);\n'
            '}\n',
            'true:false',
        ),
        (
            'Nunction Accum(Int Limit) -> Int {\n'
            '  Int A = 0;\n'
            '  Int B = 0;\n'
            '  While (A < Limit) {\n'
            '    If (A < 3) {\n'
            '      B = B + 3;\n'
            '    } Else {\n'
            '      B = B + 7;\n'
            '    }\n'
            '    A = A + 1;\n'
            '  }\n'
            '  Return B;\n'
            '}\n'
            'Open Nunction Main() {\n'
            '  Int Res = Accum(5);\n'
            '  Print(\\V"B={Res}");\n'
            '}\n',
            'B=23',
        ),
        (
            'Open Nunction Main() {\n'
            '  Int X = 0;\n'
            '  While (X < 10) {\n'
            '    X = X + 1;\n'
            '    If (X == 4) {\n'
            '      Stop;\n'
            '    }\n'
            '  }\n'
            '  Print(2 ** 5 + X);\n'
            '}\n',
            '36',
        ),
    ],
    'arimo79030': [
        (
            'package hello;\n'
            'public class Application {\n'
            '    public static main() : Void {\n'
            '        IO.println("Hello, Arimo!");\n'
            '    }\n'
            '}\n',
            'Hello, Arimo!\n',
        ),
        (
            'package safety;\n'
            'public class Application {\n'
            '    public static main() : Void {\n'
            '        String? title = null;\n'
            '        String safe = title ?? "unknown";\n'
            '        Integer? len = title?.length();\n'
            '        Integer n = len ?? 0;\n'
            '        IO.print("${safe}:${n}");\n'
            '    }\n'
            '}\n',
            'unknown:0',
        ),
        (
            'package pat;\n'
            'public enum Shape {\n'
            '    Circle(radius: Integer),\n'
            '    Rect(w: Integer, h: Integer)\n'
            '}\n'
            'extend String {\n'
            '    public toSlug() : String {\n'
            '        return this.toLower().replace(" ", "-").trim();\n'
            '    }\n'
            '}\n'
            'public class Application {\n'
            '    public static main() : Void {\n'
            '        defer IO.print(":done");\n'
            '        Shape s = Rect(3, 4);\n'
            '        Integer area = match (s) {\n'
            '            Circle(r) -> r * r;\n'
            '            Rect(w, h) -> w * h;\n'
            '            _ -> 0;\n'
            '        };\n'
            '        IO.print("Hello World".toSlug() + "=" + area);\n'
            '    }\n'
            '}\n',
            'hello-world=12:done',
        ),
    ],
    'synthtax79030': [
        (
            'int a = 2;\n'
            'print "hello";\n'
            'print (a + 3);\n'
            'println \'a\';\n',
            'hello5a\n',
        ),
        (
            '@header\n'
            '#include <math.h>\n'
            '@end_header\n'
            'int add(a: int, b: int) {\n'
            '  return a + b;\n'
            '}\n'
            'int main() {\n'
            '  int i = 0;\n'
            '  int s = 0;\n'
            '  while (i < 5) {\n'
            '    s = add(s, i);\n'
            '    i = i + 1;\n'
            '  }\n'
            '  println s;\n'
            '  return 0;\n'
            '}\n',
            '10\n',
        ),
        (
            'int main() {\n'
            '  osc a = Osc("sine", 440.0, 1.0, 1.0);\n'
            '  osc b = Osc("triangle", 220.0, 0.5, 2.5);\n'
            '  env e = ADSR(1.0, 2.5, 5.0, 0.7);\n'
            '  osc c = apply(e, a + b);\n'
            '  write(c, "out.wav", 2.5);\n'
            '  print c;\n'
            '  return 0;\n'
            '}\n',
            'Osc(sine,440,1.0499999999999998,2.5)',
        ),
    ],
}

# Wait: avoid floating point representation noise in positive test 3 for Synthtax!
# Notice 1.5 * 0.7 = 1.0499999999999998 in IEEE754; if we use 0.5 instead of 0.7 (1.5 * 0.5 = 0.75) or 0.8 (1.0 * 0.8 = 0.8) it is exact!
tests['synthtax79030'][2] = (
    'int main() {\n'
    '  osc a = Osc("sine", 440.0, 1.0, 1.0);\n'
    '  osc b = Osc("triangle", 220.0, 0.5, 2.5);\n'
    '  env e = ADSR(1.0, 2.5, 5.0, 0.5);\n'
    '  osc c = apply(e, a + b);\n'
    '  write(c, "out.wav", 2.5);\n'
    '  print c;\n'
    '  return 0;\n'
    '}\n',
    'Osc(sine,440,0.75,2.5)',
)

bad = {
    'kompilierer79030': 'Schreibe "missing import".\n',
    'zscript79030': 'var x:int = "not an int";\nfunc main() : void { print(x); }\n',
    'sydrogen79030': 'Open Nunction Main() {\n  Bool IsOpen = 123;\n  Print(IsOpen);\n}\n',
    'arimo79030': 'package bad;\npublic class Application {\n    public static main() : Void {\n        String name = null;\n        IO.println(name);\n    }\n}\n',
    'synthtax79030': 'int main() {\n  osc a = Osc("noise", 440.0, 1.0);\n  print a;\n  return 0;\n}\n',
}

REFS = {
    'kompilierer79030': 'https://github.com/DDP-Projekt/Kompilierer',
    'zscript79030': 'https://github.com/LuizZak/ZScript',
    'sydrogen79030': 'https://github.com/AeroForger/Sydrogen',
    'arimo79030': 'https://github.com/egecanakincioglu/arimo',
    'synthtax79030': 'https://github.com/iamvickynguyen/Synthtax',
}


def register(reg):
    for k in labels:
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79030a_{k}.js'],
            tests[k],
            REFS[k],
        )
