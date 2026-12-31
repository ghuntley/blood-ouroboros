import json

D = '__INSERT_TABLE__'
K = 'tiscript64014'


class Source(str):
    pass


def _esc(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunks(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit_tiscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = []
    for ch in _chunks(left):
        lines.append(f'stdout.print("{_esc(ch)}");\n')
    lines.append(f'stdout.print("{D}");\n')
    for ch in _chunks(right):
        lines.append(f'stdout.print("{_esc(ch)}");\n')
    res = Source(''.join(lines))
    res.raw = raw
    res.k = K
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"const d = '__INSERT_TABLE__';\nstd.out.puts({json.dumps(body)}.split({json.dumps(m)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({m!r}, d), end='')\n"


labels = {
    K: ['TIScript', 'Sciter TIScript OOP language with class/property, #symbols, $(...) stringizers, and tuple for-in / QuickJS'],
}

wrap = {K: emit_tiscript}

bad = {
    K: [
        'stdout.print("unterminated\n',
        'var x = undefinedSymbol;\n',
        'class Bad { property p(v) { bogus } }\n',
    ]
}


def register(reg):
    tests = [
        (
            'class Car {\n'
            '  function this(brand, price = 100) {\n'
            '    this.brand = brand;\n'
            '    this._price = price;\n'
            '  }\n'
            '  property price(v) {\n'
            '    get { return this._price; }\n'
            '    set { this._price = v; }\n'
            '  }\n'
            '}\n'
            'class Truck : Car {\n'
            '  function this(brand, size) {\n'
            '    super(brand, 2000);\n'
            '    this.size = size;\n'
            '  }\n'
            '}\n'
            'var cars = [new Car("Mazda"), new Truck("Volvo", 2)];\n'
            'for (var (i, car) in cars) {\n'
            '  stdout.printf("%d:%s=%d\\n", i, car.brand, car.price);\n'
            '}\n',
            '0:Mazda=100\n1:Volvo=2000\n',
        ),
        (
            'var tag = #ready;\n'
            'var name = "sciter";\n'
            'stdout.println($(tag={tag} name={name.toUpperCase()}));\n',
            'tag=#ready name=SCITER\n',
        ),
        (
            'var total = 0;\n'
            'for (var k = 1; k <= 5; ++k) total += k * k;\n'
            'stdout.print(String.printf("sum=%d", total));\n',
            'sum=55',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp64014h_tiscript.js'], tests, 'https://rosettacode.org/wiki/Category:TIScript')
