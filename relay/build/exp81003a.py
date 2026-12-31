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


def _escape_c_double(s):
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


def _escape_amba_double(s):
    return _escape_c_double(s).replace('$', '\\$')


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


def emit_olivelang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('olive-lang print wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main():\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_flamelang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'int main() {\n'
        '  var char *msg = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '  int n = 0;\n'
        '  while (msg[n] != 0c) {\n'
        '    n = n + 1;\n'
        '  }\n'
        '  Console.out(msg, n);\n'
        '  return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_minanglang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('minang-lang caliak wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'caliak "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_ambalang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('ambalang omong wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'omong("' + _escape_amba_double(left) + D + _escape_amba_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'olivelang81003': [
        'olive-lang',
        'Olive indentation-based systems language (fn main():, inferred array ownership copies, enum/match, for..in, f-strings, print) / QuickJS WASI',
    ],
    'flamelang81003': [
        'flame-lang',
        'Flame AOT C-like systems language (int main(), var/int/char *, 5s/5l/5c typed literals, if/else, while, class/struct, Console.out) / QuickJS WASI',
    ],
    'minanglang81003': [
        'minang-lang',
        'Minangkabau-keyword imperative language (variabel, jikok/selain, salai, untuak, fungsi, baliak, caliak, batua/palsu, jo/atau/indak) / QuickJS WASI',
    ],
    'ambalang81003': [
        'ambalang',
        'Ambalang Javanese-keyword statically checked language (muwani/saklek/:=, gawe, nek/lekora/nekora, muter/nganti/coli, cocok/nalika, coba/tangkep, omong) / QuickJS WASI',
    ],
}

wrap = {
    'olivelang81003': emit_olivelang,
    'flamelang81003': emit_flamelang,
    'minanglang81003': emit_minanglang,
    'ambalang81003': emit_ambalang,
}

tests = {
    'olivelang81003': [
        (
            'fn main():\n'
            '    let mut a = [1, 2]\n'
            '    let b = [a]\n'
            '    a[0] = 99\n'
            '    print(a[0])\n'
            '    print(b[0][0])\n',
            '99\n1\n',
        ),
        (
            'enum ParseError:\n'
            '    Invalid(str)\n'
            '\n'
            'fn parse_port(s: str) -> int | ParseError:\n'
            '    let n = int(s)\n'
            '    if n <= 0 or n > 65535:\n'
            '        return Invalid(s)\n'
            '    return n\n'
            '\n'
            'fn main():\n'
            '    let inputs = ["8080", "99999"]\n'
            '    for raw in inputs:\n'
            '        match parse_port(raw):\n'
            '            port:\n'
            '                print(f"Valid port: {port}")\n'
            '            Invalid(bad):\n'
            '                print(f"Invalid port: {bad}")\n',
            'Valid port: 8080\nInvalid port: 99999\n',
        ),
        (
            'fn sum_range(n: int) -> int:\n'
            '    let mut acc = 0\n'
            '    for i in range(1, n + 1):\n'
            '        if i % 2 == 0:\n'
            '            acc = acc + i\n'
            '    return acc\n'
            '\n'
            'fn main():\n'
            '    print(sum_range(8))\n',
            '20\n',
        ),
    ],
    'flamelang81003': [
        (
            'int add(int a, int b) {\n'
            '  return a + b;\n'
            '}\n'
            'int main() {\n'
            '  int x = add(20, 22);\n'
            '  if (x == 42) {\n'
            '    var char *ok = "42\\n";\n'
            '    Console.out(ok, 3l);\n'
            '  } else {\n'
            '    var char *bad = "no\\n";\n'
            '    Console.out(bad, 3l);\n'
            '  }\n'
            '  return 0;\n'
            '}\n',
            '42\n',
        ),
        (
            'int main() {\n'
            '  int a[4];\n'
            '  int i = 0;\n'
            '  int s = 0;\n'
            '  while (i < 4) {\n'
            '    a[i] = i + 1;\n'
            '    s = s + a[i];\n'
            '    i = i + 1;\n'
            '  }\n'
            '  if (s == 10) {\n'
            '    var char *msg = "sum=10";\n'
            '    Console.out(msg, 6s);\n'
            '  }\n'
            '  return 0;\n'
            '}\n',
            'sum=10',
        ),
        (
            'struct Pair {\n'
            '  int x;\n'
            '  int y;\n'
            '}\n'
            'int main() {\n'
            '  var Pair p = new Pair();\n'
            '  p.x = 65;\n'
            '  p.y = 1;\n'
            '  if (p.x == 65c && p.y != 0) {\n'
            '    var char *out = "pair-ok";\n'
            '    Console.out(out, 7l);\n'
            '  }\n'
            '  return 0;\n'
            '}\n',
            'pair-ok',
        ),
    ],
    'minanglang81003': [
        (
            'caliak "Halo Dunia!";\n'
            'variabel nama = "Minang";\n'
            'caliak "Halo " + nama + "!";\n',
            'Halo Dunia!\nHalo Minang!\n',
        ),
        (
            'fungsi factorial(n) {\n'
            '    jikok (n <= 1) {\n'
            '        baliak 1;\n'
            '    }\n'
            '    baliak n * factorial(n - 1);\n'
            '}\n'
            'variabel angka = 5;\n'
            'caliak factorial(angka);\n',
            '120\n',
        ),
        (
            'variabel total = 0;\n'
            'untuak (variabel i = 1; i <= 6; i = i + 1) {\n'
            '    jikok (i > 1 jo i < 6) {\n'
            '        total = total + i;\n'
            '    } selain jikok (i == 6 atau indak batua) {\n'
            '        total = total + 10;\n'
            '    } selain {\n'
            '        total = total + 0;\n'
            '    }\n'
            '}\n'
            'caliak total;\n',
            '24\n',
        ),
    ],
    'ambalang81003': [
        (
            'muwani jeneng = "Amba"\n'
            'muwani skor = 7\n'
            'omong("Halo, ${jeneng}! Skor: ${skor + 1}")\n',
            'Halo, Amba! Skor: 8\n',
        ),
        (
            'gawe cacah(n: angka): angka {\n'
            '    muwani total = 0\n'
            '    coli i ing 1..=n {\n'
            '        nek i % 2 == 0 { skip }\n'
            '        total += i\n'
            '    }\n'
            '    balek total\n'
            '}\n'
            'omong(cacah(7))\n',
            '16\n',
        ),
        (
            'pilihan Warna { Abang, Ijo, Biru }\n'
            'coba {\n'
            '    muwani w: Warna = Warna.Ijo\n'
            '    cocok w {\n'
            '        nalika Warna.Abang { omong("abang") }\n'
            '        nalika Warna.Ijo { ambyar("ijo-err") }\n'
            '        nekora { omong("liya") }\n'
            '    }\n'
            '} tangkep e {\n'
            '    omong("caught:" + e)\n'
            '} akhir {\n'
            '    omong("done")\n'
            '}\n',
            'caught:ijo-err\ndone\n',
        ),
    ],
}

bad = {
    'olivelang81003': 'fn main():\n    print(undefined_var)\n',
    'flamelang81003': 'int main() { return missing_var; }\n',
    'minanglang81003': 'caliak undefined_var;\n',
    'ambalang81003': 'saklek x = 1\nx = 2\n',
}


def register(reg):
    reg(
        'olivelang81003',
        'qjs',
        ['--std', '--script', '/tools/exp81003a_olivelang81003.js'],
        tests['olivelang81003'],
        'https://github.com/ecnivs/olive-lang',
    )
    reg(
        'flamelang81003',
        'qjs',
        ['--std', '--script', '/tools/exp81003a_flamelang81003.js'],
        tests['flamelang81003'],
        'https://github.com/Wilhelm15264859/flame-lang',
    )
    reg(
        'minanglang81003',
        'qjs',
        ['--std', '--script', '/tools/exp81003a_minanglang81003.js'],
        tests['minanglang81003'],
        'https://github.com/howlil/minang-lang',
    )
    reg(
        'ambalang81003',
        'qjs',
        ['--std', '--script', '/tools/exp81003a_ambalang81003.js'],
        tests['ambalang81003'],
        'https://github.com/dextryayers/ambalang',
    )
