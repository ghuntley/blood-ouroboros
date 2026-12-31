import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127: out.append('\\x%02x' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'using System;\n'
        f'class Program {{\n'
        f'  public static void Main() {{\n'
        f'    Console.Write({_qstr(pre)});\n'
        f'    Console.Write("{D}");\n'
        f'    Console.Write({_qstr(post)});\n'
        f'  }}\n'
        f'}}\n'
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"const d='{D}';\nstd.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"d='{D}'\nprint({repr(s)}.replace({repr(mark)},d),end='')\n"


wrap = {'beef64030': emit}
labels = {
    'beef64030': [
        'beef-lang',
        'Beef systems programming language (static mixin!, LIFO defer, Console.Write) / QuickJS',
    ]
}
tests = [
    (
        'using System;\n'
        'class Program {\n'
        '  static mixin Log(String tag, int v) {\n'
        '    Console.Write("[{}]={} ", tag, v);\n'
        '  }\n'
        '  public static void Main() {\n'
        '    defer Console.Write("END");\n'
        '    {\n'
        '      defer Console.Write("MID:");\n'
        '      Log!("K", 42);\n'
        '    }\n'
        '  }\n'
        '}\n',
        '[K]=42 MID:END',
    ),
    (
        'using System;\n'
        'namespace Demo {\n'
        '  class Math {\n'
        '    public static int SumTo(int n) {\n'
        '      int s = 0;\n'
        '      for (int i = 1; i <= n; i++) s = s + i;\n'
        '      return s;\n'
        '    }\n'
        '    public static void Main() {\n'
        '      Console.Write("SUM={}", SumTo(6));\n'
        '    }\n'
        '  }\n'
        '}\n',
        'SUM=21',
    ),
    (
        'class App {\n'
        '  public static void Main() {\n'
        '    var x = 9;\n'
        '    if (x > 5) Console.Write("BIG"); else Console.Write("SM");\n'
        '  }\n'
        '}\n',
        'BIG',
    ),
    (emit('beef:' + D).replace(D, 'ok'), 'beef:ok'),
]
bad = {
    'beef64030': [
        'class P { public static void Other() {} }\n',
        'class P { public static void Main() { Console.Write(missing); } }\n',
        'class P { public static void Main() { int x = 1 / 0; } }\n',
    ]
}


def register(reg):
    reg(
        'beef64030',
        'qjs',
        ['--std', '--script', '/tools/exp64030d_beef.js'],
        tests,
        'beeflang.org',
    )
