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


def emit_aviatorscript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('#{', '\\#{')
    er = _escape_c_double(right).replace('#{', '\\#{')
    prog = 'print("' + el + D + er + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_goiasscript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    assert raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'prosa("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_lin(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('${', '\\${')
    er = _escape_c_double(right).replace('${', '\\${')
    prog = (
        'pub fun Main() -> I64 {\n'
        '    Print("' + el + D + er + '")\n'
        '    0\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_javaplusplus(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'class Relay {\n'
        '    public static void main(String[] args) {\n'
        '        print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '    }\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'aviatorscript79000': [
        'aviatorscript',
        'killme2008 AviatorScript JVM scripting language (let, fn, lambda, tuple, reduce/map/filter, #{...} interpolation, p/print) / QuickJS WASI',
    ],
    'goiasscript79000': [
        'goiasscript',
        'GoiásScript Brazilian Portuguese slang language (uai/trem, prosa, faz_trem/faz_favor, se_ocê_quiser, vai_indo, mapear/filtrar) / QuickJS WASI',
    ],
    'lin79000': [
        'lin',
        'Lin native language (pub fun Main, struct, match, implicit return, for range, ${...} interpolation, std.json.Encode) / QuickJS WASI',
    ],
    'javaplusplus79000': [
        'JavaPlusPlus',
        'Java++ syntactic-sugar Java extension (public static:, print/println, -> bodies, if!, for-in, ?:, ?=, <=>, Optional ?, R"...", f"...") / QuickJS WASI',
    ],
}

wrap = {
    'aviatorscript79000': emit_aviatorscript,
    'goiasscript79000': emit_goiasscript,
    'lin79000': emit_lin,
    'javaplusplus79000': emit_javaplusplus,
}

tests = {
    'aviatorscript79000': [
        (
            'let a = tuple(1, 2, 3, 4, 5);\n'
            'let s = reduce(a, +, 0);\n'
            'p("sum=#{s}");\n',
            'sum=15\n',
        ),
        (
            'fn make_adder(k) {\n'
            '  return lambda(x) -> x + k end;\n'
            '}\n'
            'let add3 = make_adder(3);\n'
            'let xs = filter(range(1, 6), lambda(x) -> x % 2 == 1 end);\n'
            'let ys = map(xs, add3);\n'
            'print(reduce(ys, +, 0));\n',
            '18',
        ),
        (
            'let out = "";\n'
            'for i in range(0, 5) {\n'
            '  if (i == 0) {\n'
            '    out = out + "Z";\n'
            '  } elsif (i % 2 == 0) {\n'
            '    out = out + "E";\n'
            '  } else {\n'
            '    out = out + "O";\n'
            '  }\n'
            '}\n'
            'p(out);\n',
            'ZOEOE\n',
        ),
    ],
    'goiasscript79000': [
        (
            'uai nome é "Goiás"\n'
            'uai numeros é [1, 2, 3, 4, 5]\n'
            'prosa("Bem-vindo ao", nome)\n'
            'uai dobrados é numeros.mapear(x => x vezes 2)\n'
            'prosa("Dobrados:", dobrados)\n'
            'faz_trem saudar(pessoa) {\n'
            '  faz_favor "Eai " mais pessoa mais ", tudo beleza?"\n'
            '}\n'
            'prosa(saudar(nome))\n',
            'Bem-vindo ao Goiás\nDobrados: [ 2, 4, 6, 8, 10 ]\nEai Goiás, tudo beleza?\n',
        ),
        (
            'uai idade é 20\n'
            'se_ocê_quiser (idade pelo_menos 18) {\n'
            '  prosa("Maior de idade")\n'
            '} se_não {\n'
            '  prosa("Ainda criança")\n'
            '}\n'
            'vai_indo (trem i é 0; i menor_que 3; i é i mais 1) {\n'
            '  prosa("Volta", i)\n'
            '}\n',
            'Maior de idade\nVolta 0\nVolta 1\nVolta 2\n',
        ),
        (
            'faz_trem fat(n) {\n'
            '  se_ocê_quiser (n no_máximo 1) {\n'
            '    faz_favor 1\n'
            '  }\n'
            '  faz_favor n vezes fat(n menos 1)\n'
            '}\n'
            'trem k é 0\n'
            'trem acc é 0\n'
            'enquanto_tiver (k menor_que 4) {\n'
            '  acc é acc mais k\n'
            '  k é k mais 1\n'
            '}\n'
            'uai grandes é [1, 2, 3, 4].filtrar(x => x maior_que 2)\n'
            'prosa(fat(5), acc, grandes)\n',
            '120 6 [ 3, 4 ]\n',
        ),
    ],
    'lin79000': [
        (
            'import std.json\n'
            'import std.serde\n\n'
            '@serde.Serializable\n'
            'struct Progress {\n'
            '    pub percent: I64\n'
            '}\n\n'
            'pub fun Percent(x: I64) -> I64 {\n'
            '    if x < 0 {\n'
            '        return 0\n'
            '    }\n'
            '    if x > 100 {\n'
            '        return 100\n'
            '    }\n'
            '    x\n'
            '}\n\n'
            'pub fun Main() -> I64 {\n'
            '    let p1 = Progress{ percent: Percent(120) }\n'
            '    let p2 = Progress{ percent: Percent(-50) }\n'
            '    match json.Encode(p1) {\n'
            '        .Ok(body) => Println(body)\n'
            '        .Err(err) => Println("err:${err}")\n'
            '    }\n'
            '    Println("neg=${p2.percent}")\n'
            '    0\n'
            '}\n',
            '{"percent":100}\nneg=0\n',
        ),
        (
            'fun Fib(n: I64) -> I64 {\n'
            '    if n <= 1 {\n'
            '        return n\n'
            '    }\n'
            '    Fib(n - 1) + Fib(n - 2)\n'
            '}\n\n'
            'pub fun Main() -> I64 {\n'
            '    let total = 0\n'
            '    for i in 0..=6 {\n'
            '        total = total + Fib(i)\n'
            '    }\n'
            '    Print("sum=${total}")\n'
            '    0\n'
            '}\n',
            'sum=20',
        ),
        (
            'struct Pair {\n'
            '    pub a: I64\n'
            '    pub b: I64\n'
            '}\n\n'
            'fun Classify(p: Pair) -> I64 {\n'
            '    match p.a - p.b {\n'
            '        0 => 100\n'
            '        _ => {\n'
            '            if p.a > p.b { p.a * 2 } else { p.b * 3 }\n'
            '        }\n'
            '    }\n'
            '}\n\n'
            'pub fun Main() -> I64 {\n'
            '    let x = Classify(Pair{ a: 5, b: 5 })\n'
            '    let y = Classify(Pair{ a: 4, b: 7 })\n'
            '    Println("${x}:${y}")\n'
            '    0\n'
            '}\n',
            '100:21\n',
        ),
    ],
    'javaplusplus79000': [
        (
            'class Test {\n'
            'public static:\n'
            '    int dbl(int n) -> 2 * n;\n'
            '    void main(String[] args) {\n'
            '        var x = 5, y = 2;\n'
            '        var total = dbl(x) + y;\n'
            '        println f"total=%total";\n'
            '    }\n'
            '}\n',
            'total=12\n',
        ),
        (
            'class ColTest {\n'
            '    public static void main(String[] args) {\n'
            '        var nums = [10, 20, 30];\n'
            '        var sum = 0;\n'
            '        for (n in nums) {\n'
            '            if!(n == 20) {\n'
            '                sum += n;\n'
            '            }\n'
            '        }\n'
            '        String s = null;\n'
            '        var label = s ?: "ok";\n'
            '        print label, sum, (5 <=> 2);\n'
            '    }\n'
            '}\n',
            'ok 40 1',
        ),
        (
            'class OptTest {\n'
            '    public static void main(String[] args) {\n'
            '        var a = "hi"?;\n'
            '        var b = ?;\n'
            '        var r = R"a\\b";\n'
            '        var eq = ([1, 2] ?= [1, 2]);\n'
            '        println a!, b! else "empty", r, eq;\n'
            '    }\n'
            '}\n',
            'hi empty a\\b true\n',
        ),
    ],
}

bad = {
    'aviatorscript79000': 'let x = ; p(x);\n',
    'goiasscript79000': 'uai nome é "Goiás"\nprosa(nomi)\n',
    'lin79000': 'pub fun Main() -> I64 { Println(missing_var) 0 }\n',
    'javaplusplus79000': 'class Bad { public static void main(String[] args) { println missing_sym; } }\n',
}


def register(reg):
    reg(
        'aviatorscript79000',
        'qjs',
        ['--std', '--script', '/tools/exp79000a_aviatorscript79000.js'],
        tests['aviatorscript79000'],
        'https://github.com/killme2008/aviatorscript',
    )
    reg(
        'goiasscript79000',
        'qjs',
        ['--std', '--script', '/tools/exp79000a_goiasscript79000.js'],
        tests['goiasscript79000'],
        'https://github.com/Gefferson-Souza/goiasscript',
    )
    reg(
        'lin79000',
        'qjs',
        ['--std', '--script', '/tools/exp79000a_lin79000.js'],
        tests['lin79000'],
        'https://github.com/linlang-dev/lin',
    )
    reg(
        'javaplusplus79000',
        'qjs',
        ['--std', '--script', '/tools/exp79000a_javaplusplus79000.js'],
        tests['javaplusplus79000'],
        'https://github.com/raptor494/JavaPlusPlus',
    )
