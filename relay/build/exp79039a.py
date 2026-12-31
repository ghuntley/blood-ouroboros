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


def _escape_dbl(s):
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


def emit_mello(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = ['fn start():']
    for j in range(0, len(left), 8192):
        lines.append('    serial.print("' + _escape_dbl(left[j:j + 8192]) + '")')
    lines.append('    serial.print("' + D + '")')
    for j in range(0, len(right), 8192):
        lines.append('    serial.print("' + _escape_dbl(right[j:j + 8192]) + '")')
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_numfu(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    for j in range(0, len(left), 8192):
        parts.append('"' + _escape_dbl(left[j:j + 8192]) + '"')
    parts.append('"' + D + '"')
    for j in range(0, len(right), 8192):
        parts.append('"' + _escape_dbl(right[j:j + 8192]) + '"')
    prog = ' + '.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'mello79039': [
        'Mello-Programming-Language',
        'Mello indentation-based OOP embedded language (fn start/loop, class, every/on_press, serial.print/println) / QuickJS WASI',
    ],
    'numfu79039': [
        'numfu',
        'NumFu pure functional language with arbitrary-precision math, partial application, piping (|>), and composition (>>) / Python WASI',
    ],
}

wrap = {
    'mello79039': emit_mello,
    'numfu79039': emit_numfu,
}

tests = {
    'mello79039': [
        (
            'class Animal:\n'
            '    name = ""\n'
            '    fn __init__(self, animal_name):\n'
            '        self.name = animal_name\n'
            '    fn sound(self, s):\n'
            '        serial.print(self.name)\n'
            '        serial.print(": ")\n'
            '        serial.println(s)\n'
            'class Dog(Animal):\n'
            '    fn sound(self, s):\n'
            '        serial.print(self.name)\n'
            '        serial.print(" barks: ")\n'
            '        serial.println(s)\n'
            'myDog = Dog("Rex")\n'
            'fn start():\n'
            '    myDog.sound("Woof")\n',
            'Rex barks: Woof\n',
        ),
        (
            'PIN = 13\n'
            'fn add_mul(a, b) -> int:\n'
            '    return (a + b) * 2\n'
            'fn start():\n'
            '    save_memory(0, add_mul(3, 4))\n'
            '    val = read_memory(0)\n'
            '    serial.println(scale(val, 0, 20, 0, 100))\n'
            'fn loop():\n'
            '    every 1s:\n'
            '        toggle(PIN)\n'
            '        serial.println(read(PIN))\n',
            '70\n1\n',
        ),
        (
            'fn start():\n'
            '    i = 0\n'
            '    for i < 4:\n'
            '        serial.print(i)\n'
            '        i++\n'
            '    serial.print("|")\n'
            '    for y in range(2, 8, 2):\n'
            '        if y == 4:\n'
            '            continue\n'
            '        serial.print(y)\n'
            '    serial.println("")\n',
            '0123|26\n',
        ),
        (
            'arr = [10, 20, 30]\n'
            'fn start():\n'
            '    repeat 2:\n'
            '        serial.write(65)\n'
            '    serial.print(":")\n'
            '    serial.println(arr[1] + arr[2])\n',
            'AA:50\n',
        ),
    ],
    'numfu79039': [
        (
            'import sqrt from "math"\n'
            'let fibonacci = {n ->\n'
            '    if n <= 1 then n\n'
            '    else fibonacci(n - 1) + fibonacci(n - 2)\n'
            '}\n'
            'sqrt(49) ---> $ == 7\n'
            'fibonacci(10)\n',
            '55',
        ),
        (
            'import max from "math"\n'
            'let add1 = {x -> x + 1},\n'
            '    double = {x -> x * 2}\n'
            'in 5 |> (add1 >> double) ---> $ == 12\n'
            '[5, 12, 3] |> filter(_, _ > 4) |> map(_, _ * 2)\n',
            '[10, 24]',
        ),
        (
            'import pi, degrees from "math"\n'
            '0.1 + 0.2 == 0.3 ---> $ == true\n'
            'degrees(pi / 2) == 90\n',
            'true',
        ),
        (
            'import length from "std"\n'
            'let pack = {first, ...rest -> [first, length(rest), ...rest]}\n'
            'in pack(9, 8, 7)\n',
            '[9, 2, 8, 7]',
        ),
    ],
}

bad = {
    'mello79039': (
        'fn start():\n'
        'serial.println("bad indent")\n'
    ),
    'numfu79039': (
        'import sqrt from "math"\n'
        'sqrt(49) ---> $ == 8\n'
    ),
}


def register(reg):
    reg(
        'mello79039',
        'qjs',
        ['--std', '--script', '/tools/exp79039a_mello79039.js'],
        tests['mello79039'],
        'https://github.com/v3lk777-collab/Mello-Programming-Language',
    )
    reg(
        'numfu79039',
        'python',
        ['-B', '/tools/exp79039b.py', 'numfu79039'],
        tests['numfu79039'],
        'https://github.com/rphle/numfu',
    )
