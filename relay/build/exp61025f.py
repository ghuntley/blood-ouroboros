D = '__INSERT_TABLE__'


class Source(str):
    pass


_STR_TRANS = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": '\\x27',
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            'public final class Main {\n'
            '  public static void main(Out out) {\n'
            '    out.print("' + a.translate(_STR_TRANS) + '");\n'
            '    out.print("' + D + '");\n'
            '    out.print("' + b.translate(_STR_TRANS) + '");\n'
            '  }\n'
            '}\n'
        )
    else:
        body = (
            'public final class Main {\n'
            '  public static void main(Out out) {\n'
            '    out.print("' + raw.translate(_STR_TRANS) + '");\n'
            '  }\n'
            '}\n'
        )
    s = Source(body)
    s.raw = raw
    return s


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z25M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "const d='"
        + D
        + "';std.out.puts('"
        + a.translate(_JS_TRANS)
        + mark
        + b.translate(_JS_TRANS)
        + "'.split('"
        + mark
        + "').join(d));\n"
    )


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z25M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "d='"
        + D
        + "';print('"
        + a.translate(_PY_TRANS)
        + mark
        + b.translate(_PY_TRANS)
        + "'.replace('"
        + mark
        + "',d),end='')\n"
    )


labels = {
    'joee61025': ['Joe-E', 'UC Berkeley object-capability Java subset with static verifier / QuickJS'],
}

wrap = {'joee61025': emit}

bad = [
    # Mutable static field forbidden by Joe-E verifier
    'public final class Main { static int leak = 1; public static void main(Out out) {} }\n',
    # Ambient authority System.out forbidden by Joe-E verifier
    'public final class Main { public static void main(Out out) { System.out.println("x"); } }\n',
    # finally clause restricted by Joe-E verifier
    'public final class Main { public static void main(Out out) { try { } finally { } } }\n',
]

_tests = [
    (
        'public final class Counter {\n'
        '  private int val;\n'
        '  public Counter(int init) { this.val = init; }\n'
        '  public int add(int x) { this.val += x; return this.val; }\n'
        '}\n'
        'public final class Main {\n'
        '  public static void main(Out out) {\n'
        '    final Counter c = new Counter(10);\n'
        '    out.println(c.add(32));\n'
        '  }\n'
        '}\n',
        '42\n',
    ),
    (
        'public final class Main {\n'
        '  static final int BASE = 5;\n'
        '  static int fact(int n) { if (n <= 1) return 1; return n * fact(n - 1); }\n'
        '  public static void main(Out out) { out.print(fact(BASE)); }\n'
        '}\n',
        '120',
    ),
    (
        'public final class Main {\n'
        '  public static void main(Out out) {\n'
        '    int s = 0;\n'
        '    for (int i = 1; i <= 4; i++) { s += i * i; }\n'
        '    out.print("sum=" + String.valueOf(s));\n'
        '  }\n'
        '}\n',
        'sum=30',
    ),
]


def register(reg):
    reg(
        'joee61025',
        'qjs',
        ['--std', '--script', '/tools/exp61025f_joee61025.js'],
        _tests,
        'en.wikipedia.org/wiki/Joe-E',
    )
