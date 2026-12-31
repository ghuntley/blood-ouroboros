D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    '\0': '\\0',
})

_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = dict(_JS_TRANS)


def emit(raw):
    t = Source('#include <iostream>\nint main(){std::cout<<"' + raw.translate(_ESC) + '";return 0;}\n')
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z30M__'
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
    mark = '__Z30M__'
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
    'aspectcpp64028': ['AspectC++', 'Aspect-oriented C++ extension: aspect, pointcut execution/call/within, before/after/around advice, tjp->proceed/signature / QuickJS'],
}

wrap = {'aspectcpp64028': emit}

bad = [
    'aspect Broken { pointcut p() = execution("void f()");',
    'int main() { tjp->proceed(); return 0; }',
    'void helper() {}',
]

_TESTS = [
    (
        '#include <iostream>\n'
        'aspect Tracer {\n'
        '  pointcut work() = execution("int compute(...)");\n'
        '  advice work() : before() { std::cout << "[enter:" << tjp->signature() << "]"; }\n'
        '  advice work() : after() { std::cout << "[exit]"; }\n'
        '};\n'
        'int compute(int x) {\n'
        '  std::cout << "(" << x * 2 << ")";\n'
        '  return x * 2;\n'
        '}\n'
        'int main() {\n'
        '  int r = compute(21);\n'
        '  std::cout << "=" << r << std::endl;\n'
        '  return 0;\n'
        '}\n',
        '[enter:int compute(int)](42)[exit]=42\n',
    ),
    (
        'aspect Guard {\n'
        '  pointcut target() = execution("int step(...)");\n'
        '  advice target() : around() {\n'
        '    std::cout << "<";\n'
        '    int v = tjp->proceed();\n'
        '    std::cout << ">";\n'
        '    return v + 1;\n'
        '  }\n'
        '};\n'
        'int step(int a) { std::cout << a; return a * 10; }\n'
        'int main() { printf("->%d\\n", step(3)); return 0; }\n',
        '<3>->31\n',
    ),
    (
        'aspect Audit {\n'
        '  pointcut calls() = call("% emit_tag(...)") && within("main");\n'
        '  advice calls() : before() { std::cout << "CALL;"; }\n'
        '};\n'
        'void emit_tag() { std::cout << "OK"; }\n'
        'int main() {\n'
        '  for (int i = 0; i < 2; i++) { emit_tag(); }\n'
        '  return 0;\n'
        '}\n',
        'CALL;OKCALL;OK',
    ),
    (
        'int fib(int n) {\n'
        '  if (n <= 1) return n;\n'
        '  return fib(n - 1) + fib(n - 2);\n'
        '}\n'
        'int main() { std::cout << fib(7) << std::endl; return 0; }\n',
        '13\n',
    ),
]


def register(reg):
    reg(
        'aspectcpp64028',
        'qjs',
        ['--std', '--script', '/tools/exp64028b_aspectcpp64028.js'],
        _TESTS,
        'pldb.io/concepts/aspectcpp.html',
    )
