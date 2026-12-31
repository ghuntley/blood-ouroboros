import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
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
        elif ch == '\0':
            out.append('\\0')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_sina(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'write("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw
    s.k = 'sina69027'
    return s


def emit_midas(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'HDR "{_c_esc(a)}{D}{_c_esc(b)}"\n')
    s.raw = raw
    s.k = 'midas69027'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'sina69027': ['SINA', 'Aksit & Tripathi (1989) Composition Filters OOP language (conditions/inputfilters/dispatch/error) / Python'],
    'midas69027': ['MIDAS', 'Wright-Patterson AFB (1963) Modified Integration Digital Analog Simulator (CON/INT/SUM/FIN/RK4) / Python'],
}

wrap = {
    'sina69027': emit_sina,
    'midas69027': emit_midas,
}

tests = {
    'sina69027': [
        (
            'class BoundedStack interface {\n'
            '  internals:\n'
            '    items: [];\n'
            '    limit: 2;\n'
            '  conditions:\n'
            '    Empty() { return len(items) == 0; }\n'
            '    Full() { return len(items) >= limit; }\n'
            '  inputfilters:\n'
            '    guard : Error = { ~Empty => pop, ~Full => push };\n'
            '    disp : Dispatch = { True => * };\n'
            '  methods:\n'
            '    init(cap) { limit = cap; }\n'
            '    push(v) { append(items, v); }\n'
            '    pop() { return pop(items); }\n'
            '}\n'
            's = new BoundedStack(3);\n'
            's.push(10);\n'
            's.push(32);\n'
            'writeln(s.pop() + s.pop());\n',
            '42\n',
        ),
        (
            'class Base interface {\n'
            '  internals: bias: 5;\n'
            '  methods:\n'
            '    compute(x) { return x * 2 + bias; }\n'
            '}\n'
            'class Proxy interface {\n'
            '  externals: target: Base();\n'
            '  inputfilters:\n'
            '    log : Meta = { True => * };\n'
            '    disp : Dispatch = { True => *, target.* };\n'
            '  methods:\n'
            '    ping() { return "pong"; }\n'
            '}\n'
            'p = new Proxy();\n'
            'writeln(p.ping());\n'
            'writeln(p.compute(7));\n',
            '[meta:log:ping]\n'
            'pong\n'
            '[meta:log:compute]\n'
            '19\n',
        ),
        (
            'class Acc interface {\n'
            '  internals: total: 0;\n'
            '  methods:\n'
            '    sumTo(n) {\n'
            '      i = 1;\n'
            '      while (i <= n) { total = total + i; i = i + 1; }\n'
            '      return total;\n'
            '    }\n'
            '}\n'
            'a = new Acc();\n'
            'write(a.sumTo(5));\n',
            '15',
        ),
        (
            emit_sina('SN1\n"__INSERT_TABLE__"\\SN2\n').replace(D, 's9X'),
            'SN1\n"s9X"\\SN2\n',
        ),
    ],
    'midas69027': [
        (
            'CON V0 = 2.0\n'
            'CON A = 4.0\n'
            'INT V = (A, V0)\n'
            'INT X = (V, 0.0)\n'
            'DT = 0.5\n'
            'FIN T >= 1.0\n'
            'PRINT T, V, X\n',
            'T=0.0000 V=2.0000 X=0.0000\n'
            'T=0.5000 V=4.0000 X=1.5000\n'
            'T=1.0000 V=6.0000 X=4.0000\n',
        ),
        (
            'CON K = 1.0\n'
            'INT Y = (DY, 1.0)\n'
            'GAIN DY = -K * Y\n'
            'DT = 0.5\n'
            'EVERY 2\n'
            'FIN T >= 1.0\n'
            'PRINT T, Y\n',
            'T=0.0000 Y=1.0000\n'
            'T=1.0000 Y=0.3682\n',
        ),
        (
            'CON A = 3.0\n'
            'CON B = 4.0\n'
            'SUM S = A + B\n'
            'MUL P = S * 6.0\n'
            'PRINT P\n',
            'P=42.0000\n',
        ),
        (
            emit_midas('MD1\n"__INSERT_TABLE__"\\MD2\n').replace(D, 'm8X'),
            'MD1\n"m8X"\\MD2\n',
        ),
    ],
}

bad = {
    'sina69027': (
        'class Bounded interface {\n'
        '  internals: items: [];\n'
        '  conditions: Empty() { return len(items) == 0; }\n'
        '  inputfilters: guard : Error = { ~Empty => pop }; disp : Dispatch = { True => * };\n'
        '  methods: pop() { return pop(items); }\n'
        '}\n'
        'b = new Bounded();\n'
        'b.pop();\n'
    ),  # Composition Filter Error: Empty holds on pop
    'midas69027': 'SUM A = B + 1\nSUM B = A + 1\nPRINT A\n',  # Algebraic loop
}

refs = {
    'sina69027': 'pdfs.semanticscholar.org/0846/eb0b3771a8d0b3b1e1cf886c857ebe615d02.pdf',
    'midas69027': 'dl.acm.org/doi/10.1145/1464052.1464078',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp69027a.py', k], tests[k], refs[k])
