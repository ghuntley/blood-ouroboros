import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _lit(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return '"' + ''.join(out) + '"'


def _chunks(s, step=65536):
    return [f'    Out.print({_lit(s[i:i + step])});' for i in range(0, len(s), step)]


def emit_green(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _chunks(left) + [f'    Out.print("{D}");'] + _chunks(right)
    code = 'class Program\npublic:\n  proc main()\n' + '\n'.join(body) + '\n  end\nend\n'
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"const d='{D}';std.out.puts("
        + json.dumps(t.replace(D, m))
        + f".split({json.dumps(m)}).join(d));"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"d='{D}';print("
        + json.dumps(t.replace(D, m))
        + f".replace({json.dumps(m)},d),end='')"
    )


labels = {
    'green60023': [
        'Green',
        'Statically-typed OOP classes, subtyping, methods and Out stream output / QuickJS',
    ]
}

wrap = {'green60023': emit_green}

bad = {'green60023': 'class Program proc main() Out.print(unknownVar); end end'}

TESTS = [
    (
        'class Acc\n'
        '  var v : Int;\n'
        '  proc init(n : Int)\n'
        '    v = n;\n'
        '  end\n'
        '  func add(k : Int) : Int\n'
        '    v = v + k;\n'
        '    return v;\n'
        '  end\n'
        'end\n'
        'class Program\n'
        '  proc main()\n'
        '    var a = new Acc(10);\n'
        '    Out.println(a.add(32));\n'
        '  end\n'
        'end',
        '42\n',
    ),
    (
        'class Base\n'
        '  func tag() : String return "B"; end\n'
        'end\n'
        'class Sub subclassOf Base\n'
        '  func tag() : String return "S"; end\n'
        'end\n'
        'class Program\n'
        '  proc main()\n'
        '    var x : Base = new Sub();\n'
        '    Out.print(x.tag());\n'
        '  end\n'
        'end',
        'S',
    ),
    (
        'class Program\n'
        '  proc main()\n'
        '    var a : Int = 0;\n'
        '    var b : Int = 1;\n'
        '    var i : Int = 0;\n'
        '    while i < 7 do\n'
        '      var t : Int = a + b;\n'
        '      a = b;\n'
        '      b = t;\n'
        '      i = i + 1;\n'
        '    endwhile\n'
        '    Out.print(a);\n'
        '  end\n'
        'end',
        '13',
    ),
    (
        'class Program\n'
        '  proc main()\n'
        '    var x : Int = 5;\n'
        '    if x > 3 then Out.print("ok:" + x); else Out.print("no"); endif\n'
        '  end\n'
        'end',
        'ok:5',
    ),
]


def register(reg):
    reg(
        'green60023',
        'qjs',
        ['--std', '--script', '/tools/exp60023c_green60023.js'],
        TESTS,
        'arxiv.org/abs/1306.5930',
    )
