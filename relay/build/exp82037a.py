D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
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


def _split_line_table(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('newline-printing wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    return _escape_c_double(left) + D + _escape_c_double(right)


def _split_raw_table(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _escape_c_double(left) + D + _escape_c_double(right)


def emit_llts(raw):
    lit = _split_line_table(raw).replace('$', '\\$')
    prog = (
        "pub @func main() {\n"
        f'    print("{lit}");\n'
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_nihil(raw):
    lit = _split_raw_table(raw)
    prog = f'>> "{lit}";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_boing(raw):
    lit = _split_raw_table(raw)
    prog = f'p"{lit}"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_ply(raw):
    lit = _split_line_table(raw)
    prog = f'print("{lit}")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_lazycat(raw):
    lit = _split_line_table(raw)
    prog = (
        "main:\n"
        f'    print "{lit}"\n'
        "endmain\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_asatsuyu(raw):
    lit = _split_line_table(raw)
    prog = (
        "pub fn main() {\n"
        f'  io.println("{lit}")\n'
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_chopped(raw):
    lit = _split_line_table(raw)
    prog = f'say "{lit}"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_fkclang(raw):
    lit = _split_line_table(raw)
    prog = f'print("{lit}");\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'llts82037': ['llts', 'LLTS strictly-typed systems language (@struct, @func, $ bindings, @const, @if/@for, |>) / QuickJS WASI'],
    'nihil82037': ['nihil', 'Nihil keywordless language (* loops, || branches, :, >>, _, #, $, maps/arrays) / QuickJS WASI'],
    'boing82037': ['boing', 'Boing single-char prefix-opcode esolang (p, w, l, f, e, i, c, A-Z vars, {...} blocks) / QuickJS WASI'],
    'ply82037': ['ply-tensor-language', 'Ply pure tensor-algebra language (:=, ?:, @ matmul, .T, softmax, relu, arange, sum) / QuickJS WASI'],
    'lazycat82037': ['lazy_cat_lang', 'Lazy Cat typed imperative language (main:/endmain, fun/endfun, :int/:str, for/to, if/endif) / QuickJS WASI'],
    'asatsuyu82037': ['Asatsuyu', 'Asatsuyu statically-typed functional language (pub fn, pub type, match, |>, <>, Ok/Error, list/string) / QuickJS WASI'],
    'chopped82037': ['Chopped', 'Chopped kitchen-style imperative language (set ... to ..., say, if/then do/otherwise, for ... times) / QuickJS WASI'],
    'fkclang82037': ['fkclang', 'Fkclang C-like functional/imperative language (cong, set, fk(...) { -> ...; }, if/else, arrays/maps, len) / QuickJS WASI'],
}

wrap = {
    'llts82037': emit_llts,
    'nihil82037': emit_nihil,
    'boing82037': emit_boing,
    'ply82037': emit_ply,
    'lazycat82037': emit_lazycat,
    'asatsuyu82037': emit_asatsuyu,
    'chopped82037': emit_chopped,
    'fkclang82037': emit_fkclang,
}

tests = {
    'llts82037': [
        (
            '@struct Vec2 {\n'
            '    x: f64;\n'
            '    y: f64;\n'
            '    @func length(self): f64 {\n'
            '        return (self.x * self.x + self.y * self.y) ** 0.5;\n'
            '    }\n'
            '}\n'
            '@func scale(v: Vec2, factor: f64): Vec2 {\n'
            '    return Vec2 { x: v.x * factor, y: v.y * factor };\n'
            '}\n'
            'pub @func main() {\n'
            '    $v = Vec2 { x: 3.0, y: 4.0 };\n'
            '    $w = scale(v, 2.0);\n'
            '    print(w.length());\n'
            '}\n',
            '10\n',
        ),
        (
            '@func add1(x: i64): i64 { return x + 1; }\n'
            '@func mul3(x: i64): i64 { return x * 3; }\n'
            'pub @func main() {\n'
            '    @const base = 4;\n'
            '    $res = base |> add1 |> mul3;\n'
            '    print(res);\n'
            '}\n',
            '15\n',
        ),
        (
            'pub @func main() {\n'
            '    $sum = 0;\n'
            '    @for (1..6) |i| {\n'
            '        @if (i % 2 == 1) {\n'
            '            sum = sum + i;\n'
            '        }\n'
            '    }\n'
            '    print(sum);\n'
            '}\n',
            '9\n',
        ),
    ],
    'nihil82037': [
        (
            'fib(n = 0) {\n'
            '    n < 2 { : n; }\n'
            '    : fib(n - 1) + fib(n - 2);\n'
            '}\n'
            '>> fib(10);\n'
            '>> "\\n";\n',
            '55\n',
        ),
        (
            'find(v = [0], x = 0) {\n'
            '    i = 0;\n'
            '    * i < #v {\n'
            '        v[i] == x { : i; }\n'
            '        i = i + 1;\n'
            '    }\n'
            '    : _;\n'
            '}\n'
            'pos = find([5, 8, 13], 8) || -1;\n'
            '3 { >> pos; }\n'
            '>> "\\n";\n',
            '111\n',
        ),
        (
            'words = "  pear, apple, fig ".trim().split(", ");\n'
            '>> words.sort().join(" < ") + "\\n";\n'
            'm = {"ana": 30};\n'
            'm["bob"] = 12;\n'
            '>> (m["ana"] || 0) + (m["missing"] || 5);\n'
            '>> "\\n";\n',
            'apple < fig < pear\n35\n',
        ),
    ],
    'boing82037': [
        (
            'wI 0\n'
            'l<I 5 {\n'
            '    p(I " ")\n'
            '    wI +(I 1)\n'
            '}\n'
            'p"\\n"\n',
            '0 1 2 3 4 \n',
        ),
        (
            'wADD {\n'
            '    +(i(_ 0) i(_ 1))\n'
            '}\n'
            'p(eADD[10 32])\n'
            'n\n',
            '42\n',
        ),
        (
            'wTEST_STR "hello"\n'
            'wTEST_COPY cTEST_STR\n'
            'w(iTEST_COPY 0) 63\n'
            'p(TEST_STR " -> " TEST_COPY "\\n")\n',
            'hello -> ?ello\n',
        ),
    ],
    'ply82037': [
        (
            'A := [[1, 2], [3, 4]]\n'
            'B := [[5, 6], [7, 8]]\n'
            'C := A @ B.T\n'
            'print(C)\n',
            '[[17, 23], [39, 53]]\n',
        ),
        (
            'x := [-2, 0, 3, -1, 5]\n'
            'r := relu(x)\n'
            'm := x > 0 ? x * 2 : 0\n'
            'print(sum(r), sum(m))\n',
            '8 16\n',
        ),
        (
            'v := arange(1, 5)\n'
            'M := reshape(v, 2, 2)\n'
            'I := eye(2)\n'
            'print(sum(M + I), mean(v))\n',
            '12 2.5\n',
        ),
    ],
    'lazycat82037': [
        (
            'fun square(n:int):\n'
            '    return n * n\n'
            'endfun\n'
            'main:\n'
            '    a:int = 7\n'
            '    print square(a)\n'
            'endmain\n',
            '49\n',
        ),
        (
            'main:\n'
            '    total:int = 0\n'
            '    for i in 1 to 5:\n'
            '        total = total + i\n'
            '    endfor\n'
            '    print total\n'
            'endmain\n',
            '15\n',
        ),
        (
            'main:\n'
            '    msg:str = "lazy"\n'
            '    x:int = 10\n'
            '    if x > 5:\n'
            '        print msg + "_cat"\n'
            '    endif\n'
            'endmain\n',
            'lazy_cat\n',
        ),
    ],
    'asatsuyu82037': [
        (
            'pub fn main() {\n'
            '  [1, -3, 5, -2, 8]\n'
            '  |> list.filter(fn(x) { x > 0 })\n'
            '  |> list.map(fn(x) { x * 2 })\n'
            '  |> io.println\n'
            '}\n',
            '[2, 10, 16]\n',
        ),
        (
            'pub type Shape {\n'
            '  Circle(radius: Float)\n'
            '  Rectangle(width: Float, height: Float)\n'
            '}\n'
            'pub fn area(shape: Shape) -> Float {\n'
            '  match shape {\n'
            '    Circle(r) -> 3 * r * r\n'
            '    Rectangle(w, h) -> w * h\n'
            '  }\n'
            '}\n'
            'pub fn main() {\n'
            '  let s = Rectangle(4, 7)\n'
            '  io.println(area(s))\n'
            '}\n',
            '28\n',
        ),
        (
            'pub fn parse_age(input: String) -> Result(Int, String) {\n'
            '  match int.parse(input) {\n'
            '    Ok(n) if n >= 0 && n <= 150 -> Ok(n)\n'
            '    Ok(_) -> Error("out of range")\n'
            '    Error(_) -> Error("not a number")\n'
            '  }\n'
            '}\n'
            'pub fn main() {\n'
            '  let res = parse_age("42")\n'
            '  match res {\n'
            '    Ok(v) -> io.println("age=" <> v)\n'
            '    Error(e) -> io.println(e)\n'
            '  }\n'
            '}\n',
            'age=42\n',
        ),
    ],
    'chopped82037': [
        (
            'set apples to 5\n'
            'set total to apples * 2 + 3\n'
            'say total\n',
            '13\n',
        ),
        (
            'set heat to 200\n'
            'if (heat > 180) then do say "Too hot!" otherwise say "Just right."\n'
            'set ingredients to 10\n'
            'say "Inventory full" if ingredients == 10 otherwise say "Keep gathering."\n',
            'Too hot!\nInventory full\n',
        ),
        (
            'set acc to 1\n'
            'for 4 times set acc to acc * 3\n'
            'say acc\n',
            '81\n',
        ),
    ],
    'fkclang82037': [
        (
            'cong fib = fk(n) {\n'
            '  if (n < 2) {\n'
            '    -> n;\n'
            '  } else {\n'
            '    -> fib(n - 1) + fib(n - 2);\n'
            '  }\n'
            '}\n'
            'print(fib(8));\n',
            '21\n',
        ),
        (
            'cong twice = fk(f, x) {\n'
            '  -> f(f(x));\n'
            '}\n'
            'cong addTwo = fk(x) {\n'
            '  -> x + 2;\n'
            '}\n'
            'print(twice(addTwo, 5));\n',
            '9\n',
        ),
        (
            'cong arr = [10, 20, 30];\n'
            'cong mp = {a: 7, b: 8};\n'
            'set arr[1] = mp.a + mp["b"];\n'
            'print(arr[1], len(arr));\n',
            '15 3\n',
        ),
    ],
}

bad = {
    'llts82037': 'pub @func main() {\n    @const x = 10;\n    x = 20;\n}\n',
    'nihil82037': '>> undefined_var;\n',
    'boing82037': 'wTEST +(1\n',
    'ply82037': 'x := 1\nx := 2\nprint(x)\n',
    'lazycat82037': 'main:\n    a:int = "not_an_int"\nendmain\n',
    'asatsuyu82037': 'pub fn main() {\n  let x = unknown_ident\n}\n',
    'chopped82037': 'say missing_var\n',
    'fkclang82037': 'cong x = 1;\nset missing = 2;\n',
}


def register(reg):
    reg('llts82037', 'qjs', ['--std', '--script', '/tools/exp82037a_llts82037.js'], tests['llts82037'], 'https://github.com/Judeadeniji/llts')
    reg('nihil82037', 'qjs', ['--std', '--script', '/tools/exp82037a_nihil82037.js'], tests['nihil82037'], 'https://github.com/nihillang/nihil')
    reg('boing82037', 'qjs', ['--std', '--script', '/tools/exp82037a_boing82037.js'], tests['boing82037'], 'https://github.com/zeroxthreef/boing')
    reg('ply82037', 'qjs', ['--std', '--script', '/tools/exp82037a_ply82037.js'], tests['ply82037'], 'https://github.com/lesterppo/ply-tensor-language')
    reg('lazycat82037', 'qjs', ['--std', '--script', '/tools/exp82037a_lazycat82037.js'], tests['lazycat82037'], 'https://github.com/Lucasfrota/lazy_cat_lang')
    reg('asatsuyu82037', 'qjs', ['--std', '--script', '/tools/exp82037a_asatsuyu82037.js'], tests['asatsuyu82037'], 'https://github.com/Kaikei-e/Asatsuyu')
    reg('chopped82037', 'qjs', ['--std', '--script', '/tools/exp82037a_chopped82037.js'], tests['chopped82037'], 'https://github.com/matthewl580/Chopped')
    reg('fkclang82037', 'qjs', ['--std', '--script', '/tools/exp82037a_fkclang82037.js'], tests['fkclang82037'], 'https://github.com/cpf2021-gif/fkclang')
