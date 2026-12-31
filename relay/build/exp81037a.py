D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    return res


def _escape_c_double(s, escape_brace=False):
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
        elif escape_brace and c == '{':
            out.append('\\{')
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


def emit_naskah(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('naskah wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'tulis("' + _escape_c_double(left, escape_brace=True) + D + _escape_c_double(right, escape_brace=True) + '")\n'
    return _make_source(raw, prog)


def emit_violette(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Violette wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'func main() {\n    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog)


def emit_bulb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog)


def emit_buildlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('buildlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main() ~ Console {\n    println!("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, prog)


def emit_tinkerscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog)


def emit_lube(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lube wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left, escape_brace=True) + D + _escape_c_double(right, escape_brace=True) + '")\n'
    return _make_source(raw, prog)


wrap = {
    'naskah81037': emit_naskah,
    'violette81037': emit_violette,
    'bulb81037': emit_bulb,
    'buildlang81037': emit_buildlang,
    'tinkerscript81037': emit_tinkerscript,
    'lube81037': emit_lube,
}


SPECS = {
    'naskah81037': (
        'naskah',
        'Indonesian-syntax programming language with classes, inheritance, loops, and error handling / CPython WASI',
        'https://github.com/pveyes/naskah',
        [
            (
                'Hewan(nama) {\n'
                '  .nama = nama\n'
                '  suara() {\n'
                '    hasilkan "..."\n'
                '  }\n'
                '}\n'
                'Kucing(nama) turunan Hewan(nama) {\n'
                '  suara() {\n'
                '    hasilkan "meong, bukan {..suara()}"\n'
                '  }\n'
                '}\n'
                'misal daftar = [Hewan("Burung"), Kucing("Tom")]\n'
                'untuk setiap h dalam daftar {\n'
                '  tulis("{h.nama} bilang {h.suara()}")\n'
                '}\n',
                'Burung bilang ...\nTom bilang meong, bukan ...\n',
            ),
            (
                'fungsi faktorial(n) {\n'
                '  jika n <= 1 {\n'
                '    hasilkan 1\n'
                '  } lain {\n'
                '    hasilkan n * faktorial(n - 1)\n'
                '  }\n'
                '}\n'
                'konstan target = 5\n'
                'misal i = 1\n'
                'misal jumlah = 0\n'
                'selama i <= target {\n'
                '  jumlah = jumlah + i\n'
                '  i = i + 1\n'
                '}\n'
                'tulis("fact={faktorial(target)} sum={jumlah}")\n',
                'fact=120 sum=15\n',
            ),
            (
                'misal hasil = ""\n'
                'misal kode = 2\n'
                'pilih kode {\n'
                '  saat 1: hasil = "satu"\n'
                '  saat 2: hasil = "dua"\n'
                '  bawaan: hasil = "lain"\n'
                '}\n'
                'coba {\n'
                '  ulang 3 {\n'
                '    hasil = hasil + "!"\n'
                '  }\n'
                '  lempar hasil\n'
                '} tangkap err {\n'
                '  tulis("caught:" + err)\n'
                '} akhirnya {\n'
                '  tulis("done")\n'
                '}\n',
                'caught:dua!!!\ndone\n',
            ),
        ],
        [
            'tulis(variabel_tidak_ada)\n',
            'lempar "boom"\n',
            'konstan k = 1\nk = 2\n',
        ],
    ),
    'violette81037': (
        'Violette',
        'Statically typed language with struct/extend, ~> sprout pipelines, variants/match, and defer / CPython WASI',
        'https://github.com/Krev3tka/Violette',
        [
            (
                'using math (sqrt)\n'
                'struct Point { x: Float64, y: Float64 }\n'
                'extend Point {\n'
                '    func distance(self: Point, other: Point) -> Float64 {\n'
                '        let dx = self.x - other.x\n'
                '        let dy = self.y - other.y\n'
                '        return sqrt((dx * dx) + (dy * dy))\n'
                '    }\n'
                '}\n'
                'func main() {\n'
                '    let p1 = Point { x: 0.0, y: 0.0 }\n'
                '    let p2 = Point { x: 3.0, y: 4.0 }\n'
                '    println(p1.distance(p2))\n'
                '    let r = (-64.0).abs().sqrt()\n'
                '    println(r)\n'
                '}\n',
                '5.0\n8.0\n',
            ),
            (
                'func wrap_a(s: String) -> String { return "[" + s + "]" }\n'
                'func wrap_b(s: String) -> String { return "<" + s + ">" }\n'
                'variant Result { Win(Int), Fail(String) }\n'
                'func main() {\n'
                '    let out = "vio" ~> wrap_a ~> wrap_b\n'
                '    let res = Result.Win(200)\n'
                '    let code = match res {\n'
                '        Win(c) => c,\n'
                '        Fail(msg) => 500,\n'
                '    }\n'
                '    let sign = if code > 0: 1 else if code == 0: 0 else: -1\n'
                '    println(out + ":" + code.to_string() + ":" + sign.to_string())\n'
                '}\n',
                '<[vio]>:200:1\n',
            ),
            (
                'func trace_defer() {\n'
                '    defer println("first_added_last_run")\n'
                '    defer println("second_added_first_run")\n'
                '    let t = "Violette"\n'
                '    if !t.is_empty() {\n'
                '        println("len=" + t.len().to_string())\n'
                '    }\n'
                '}\n'
                'func main() {\n'
                '    trace_defer()\n'
                '    println(clamp(150, 0, 100))\n'
                '}\n',
                'len=8\nsecond_added_first_run\nfirst_added_last_run\n100\n',
            ),
        ],
        [
            'func main() {\n    println(unknown_ident)\n}\n',
            'func main() {\n    let x = 1 + "bad"\n}\n',
            'func main() {\n    let x =\n}\n',
        ],
    ),
    'bulb81037': (
        'bulb',
        'Lightweight Scheme-like Lisp dialect with def, lambda closures, lists, and variadic print / CPython WASI',
        'https://github.com/bnzis/bulb',
        [
            (
                '(def (print-list l)\n'
                '    (if (and (list? l) (not (null? l)))\n'
                '        (begin\n'
                '            (print (car l) " ")\n'
                '            (print-list (cdr l)))))\n'
                '(print-list (list 1 2 3 4 5))\n'
                '(print "\\n")\n',
                '1 2 3 4 5 \n',
            ),
            (
                '(def make-adder (lambda (k) (lambda (x) (+ x k))))\n'
                '(def add10 (make-adder 10))\n'
                '(def (abs x) (if (> x 0) x (* x -1)))\n'
                '(print (add10 (abs -7)) "\\n")\n',
                '17\n',
            ),
            (
                '(def (fact n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(def (sum-list l) (if (null? l) 0 (+ (car l) (sum-list (cdr l)))))\n'
                '(print (fact 6) ":" (sum-list (cons 10 (list 20 30))) ":" (or #f #t) "\\n")\n',
                '720:60:#t\n',
            ),
        ],
        [
            '(def x (+ 1 2)\n',
            '(print missing_symbol)\n',
            '(car (list))\n',
        ],
    ),
    'buildlang81037': (
        'buildlang',
        'Deterministic systems language with effect signatures, colon-equations, fixed arrays, and byte indexing / CPython WASI',
        'https://github.com/HarperZ9/buildlang',
        [
            (
                'q0 n: n * n + 1\n'
                'fn main() ~ Console {\n'
                '    [5]table\n'
                '    mut sum = 0\n'
                '    for i in 0..5 {\n'
                '        table[i] = q0(i)\n'
                '        sum = sum + table[i]\n'
                '    }\n'
                '    let prev = sum++\n'
                '    println!("prev={} next={}", prev, sum)\n'
                '}\n',
                'prev=35 next=36\n',
            ),
            (
                'fn checksum(s: &str) -> i64 {\n'
                '    mut h = 2166136261\n'
                '    for i in 0..#s {\n'
                '        h = (h ^ s[i]) * 16777619\n'
                '    }\n'
                '    return h & 65535\n'
                '}\n'
                'fn main() ~ Console {\n'
                '    println!("len={} chk={}", $"BLD", checksum("BLD"))\n'
                '}\n',
                'len=3 chk=45309\n',
            ),
            (
                'struct Pair { a: i64, b: i64 }\n'
                'fn fib(n: i64) -> i64 {\n'
                '    if n <= 1 { return n }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'fn main() ~ Console {\n'
                '    let p = Pair { a: fib(7), b: fib(8) }\n'
                '    println!("{}+{}={}", p.a, p.b, p.a + p.b)\n'
                '}\n',
                '13+21=34\n',
            ),
        ],
        [
            'fn main() ~ Console {\n    println!("{}", undefined_var);\n}\n',
            'fn main() ~ Console {\n    [3]arr\n    arr[9] = 1\n}\n',
            'fn main() ~ Console {\n    println!("unclosed)\n}\n',
        ],
    ),
    'tinkerscript81037': (
        'TinkerScript',
        'Dynamically-typed language with classes, getters, closures, curried lambdas, slicing, maps, and try/catch / CPython WASI',
        'https://github.com/sravand123/TinkerScript',
        [
            (
                'class Rectangle {\n'
                '    init(w, h) { this.w = w; this.h = h; }\n'
                '    area { return this.w * this.h; }\n'
                '}\n'
                'class Square < Rectangle {\n'
                '    init(s) { super.init(s, s); }\n'
                '    static twice(s) { return Square(s * 2); }\n'
                '}\n'
                'println(Square(5).area, Square.twice(3).area);\n',
                '25 36\n',
            ),
            (
                'adder := x -> y -> x + y;\n'
                'fun sum(...vals) {\n'
                '    total := 0;\n'
                '    for (i := 0; i < len(vals); i++) { total += vals[i]; }\n'
                '    return total;\n'
                '}\n'
                'arr := [1, 2, 3, 4, 5];\n'
                'sub := arr[1:4];\n'
                'ext := [...sub, adder(10)(5)];\n'
                'println(sum(...ext), ext[0] > 0 ? "pos" : "neg");\n',
                '24 pos\n',
            ),
            (
                'm := {"a": 1, "b": 2};\n'
                'try {\n'
                '    println(2 + [1, 2]);\n'
                '} catch (err) {\n'
                '    print(err.message, "|");\n'
                '}\n'
                'x := 1;\n'
                'switch (x) {\n'
                '    case 0: print("zero"); break;\n'
                '    case 1: print("one", len(m.keys())); break;\n'
                '    default: print("other");\n'
                '}\n',
                'Error: Operands must be two numbers or two strings. |one 2',
            ),
        ],
        [
            'throw Error("uncaught");\n',
            'println(missing_var);\n',
            'var = 5;\n',
        ],
    ),
    'lube81037': (
        'lube',
        'Pure-C99-style value-semantics language with Copy-on-Write lists, | pipes, lambdas, and exact Money / CPython WASI',
        'https://github.com/lubelang/lube',
        [
            (
                'imut words = "the quick brown fox jumps over the lazy dog".split()\n'
                'imut longest = words\n'
                '  | filter(fn(w) => len(w) > 3)\n'
                '  | map(fn(w) => w.upper())\n'
                '  | sort()\n'
                'print("long words: {longest.join(", ")}")\n'
                'mut a = [1, 2, 3]\n'
                'mut b = a\n'
                'b.push(4)\n'
                'print(a, b)\n',
                'long words: BROWN, JUMPS, LAZY, OVER, QUICK\n[1, 2, 3] [1, 2, 3, 4]\n',
            ),
            (
                'print(m(0.1) + m(0.2) == m(0.3))\n'
                'print(m(100).split(3))\n'
                'mut total = 0\n'
                'for i in 1..6 {\n'
                '  total = total + i\n'
                '}\n'
                'print(total)\n',
                'true\n[$33.34, $33.33, $33.33]\n15\n',
            ),
            (
                'fn fact(n) {\n'
                '  if n <= 1 { return 1 }\n'
                '  return n * fact(n - 1)\n'
                '}\n'
                'print(fact(5), 2 ** 10, 10 ^ 6)\n',
                '120 1024 12\n',
            ),
        ],
        [
            'imut x = 1\nx = 2\n',
            'print(missing_var)\n',
            'fn bad( { }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81037a.py', k], tests, ref)
