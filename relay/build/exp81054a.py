D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_c_str(s):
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


def _lape_args(s):
    if not s:
        return []
    args = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '"':
            if buf:
                args.append('"' + ''.join(buf) + '"')
                buf = []
            args.append("'\"'")
        elif o < 32 and ch not in '\n\r\t':
            if buf:
                args.append('"' + ''.join(buf) + '"')
                buf = []
            args.append(f'#{o}')
        else:
            buf.append(ch)
    if buf:
        args.append('"' + ''.join(buf) + '"')
    return args


def emit_lape(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    args = _lape_args(left) + ['"' + D + '"'] + _lape_args(right)
    text = 'begin\n  Write(' + ', '.join(args) + ');\nend.\n'
    return _make_source(raw, text, 'lape81054')


def emit_jaithon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jaithon wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = 'print("' + _esc_c_str(left) + D + _esc_c_str(right) + '")\n'
    return _make_source(raw, text, 'jaithon81054')


def emit_hyperbeexs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = '"' + _esc_c_str(left) + D + _esc_c_str(right) + '";\n'
    return _make_source(raw, text, 'hyperbeexs81054')


def emit_ylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    el = _esc_c_str(left).replace('{', '{{').replace('}', '}}')
    er = _esc_c_str(right).replace('{', '{{').replace('}', '}}')
    text = 'print("' + el + D + er + '");\n'
    return _make_source(raw, text, 'ylang81054')


def emit_projectabyss(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ProjectAbyss wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = 'void main() {\n    print("' + _esc_c_str(left) + D + _esc_c_str(right) + '");\n}\n'
    return _make_source(raw, text, 'projectabyss81054')


def emit_sorayunara(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('sorayunara wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = 'fn main() -> Int {\n    print("' + _esc_c_str(left) + D + _esc_c_str(right) + '")\n    return 0\n}\n'
    return _make_source(raw, text, 'sorayunara81054')


def emit_ratchetlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ratchet-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = (
        'module main;\n'
        'fn bool program() {\n'
        '    echo("' + _esc_c_str(left) + D + _esc_c_str(right) + '");\n'
        '    return false;\n'
        '}\n'
    )
    return _make_source(raw, text, 'ratchetlang81054')


def _encode_chunk(s):
    marker = '@#'
    has_marker = marker in s
    ctrl = sorted({ord(c) for c in s if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})
    if has_marker:
        s = s.replace(marker, marker + 'a')
    s = (
        s.replace('\\', marker + 'b')
        .replace("'", marker + 'q')
        .replace('"', marker + 'd')
        .replace('\n', marker + 'n')
        .replace('\r', marker + 'r')
        .replace('\t', marker + 'v')
    )
    for o in ctrl:
        s = s.replace(chr(o), f'{marker}x{o:02x}')
    return s, marker, has_marker, ctrl


def _js_expr_chunk(s):
    enc, marker, has_marker, ctrl = _encode_chunk(s)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc:
            expr += f".split('{tok}').join({repl})"
    return expr


def _py_expr_chunk(s):
    enc, marker, has_marker, ctrl = _encode_chunk(s)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc:
            expr += f".replace('{tok}', {repl})"
    return expr


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    res = f"std.out.puts({_js_expr_chunk(left)} + '{D}' + {_js_expr_chunk(right)});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    res = f"print(({_py_expr_chunk(left)} + '{D}' + {_py_expr_chunk(right)}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'lape81054': emit_lape,
    'jaithon81054': emit_jaithon,
    'hyperbeexs81054': emit_hyperbeexs,
    'ylang81054': emit_ylang,
    'projectabyss81054': emit_projectabyss,
    'sorayunara81054': emit_sorayunara,
    'ratchetlang81054': emit_ratchetlang,
}

SPECS = {
    'lape81054': (
        'lape',
        'Pascal-derived scripting language with local declarations, operators, control flow, and multiline strings / CPython WASI',
        'https://github.com/nielsAD/lape',
        [
            (
                'function SumRange(lo, hi: Int32): Int32;\n'
                'var\n'
                '  i: Int32;\n'
                'begin\n'
                '  Result := 0;\n'
                '  for i := lo to hi do\n'
                '    Result += i;\n'
                'end;\n'
                '\n'
                'begin\n'
                '  WriteLn("sum=", SumRange(1, 10));\n'
                'end.\n',
                'sum=55\n',
            ),
            (
                'function Fact(n: Int32): Int32;\n'
                'begin\n'
                '  if n <= 1 then\n'
                '    Exit(1);\n'
                '  Result := n * Fact(n - 1);\n'
                'end;\n'
                '\n'
                'var\n'
                '  a: Array of Int32;\n'
                'begin\n'
                '  a.SetLength(3);\n'
                '  a[0] := 4; a[1] := 5; a[2] := Fact(4);\n'
                '  WriteLn(a.Pop(), ":", a[0] + a[1]);\n'
                'end.\n',
                '24:9\n',
            ),
            (
                'var\n'
                '  x: Int32 = 17;\n'
                'begin\n'
                '  case x mod 3 of\n'
                '    0: Write("zero");\n'
                '    1: Write("one");\n'
                '    2: Write("two");\n'
                '  end;\n'
                '  WriteLn("-", (1 shl 3) xor 3);\n'
                'end.\n',
                'two-11\n',
            ),
            (
                emit_lape('line1\n"q"\n__INSERT_TABLE__\nend\n').replace(D, 'LAPE'),
                'line1\n"q"\nLAPE\nend\n',
            ),
        ],
        [
            'begin\n  WriteLn("unclosed);\nend.\n',
            'begin\n  x := ;\nend.\n',
            'begin\n  WriteLn(10 div 0);\nend.\n',
        ],
    ),
    'jaithon81054': (
        'jaithon',
        'Java/Rust/Python-inspired language with let/var/fn/enum/class/match, comprehensions, closures, and f-strings / CPython WASI',
        'https://github.com/abhiramasonny/jaithon',
        [
            (
                'enum Shape { Circle(r: int), Rect(w: int, h: int) }\n'
                'fn area2(s: Shape) -> int {\n'
                '    return match s {\n'
                '        Shape.Circle(r) => r * r * 3,\n'
                '        Shape.Rect(w, h) => w * h,\n'
                '    }\n'
                '}\n'
                'let s = Shape.Rect(6, 7)\n'
                'print(f"area={area2(s)}")\n',
                'area=42\n',
            ),
            (
                'let squares = [x ** 2 for x in 0..8 if x % 2 == 0]\n'
                'let total = squares.map(|x| x + 1).reduce(0, |acc, x| acc + x)\n'
                'let maybe: int? = null\n'
                'print(f"{total}:{maybe ?? -1}")\n',
                '60:-1\n',
            ),
            (
                'class Counter {\n'
                '    pub var n: int\n'
                '    fn init(self, start: int) { self.n = start }\n'
                '    pub fn add(self, d: int) -> int { self.n += d; return self.n }\n'
                '}\n'
                'let c = Counter(10)\n'
                'print(c.add(15))\n',
                '25\n',
            ),
            (
                emit_jaithon('a\\b"c\n__INSERT_TABLE__\n').replace(D, 'JAI'),
                'a\\b"c\nJAI\n',
            ),
        ],
        [
            'let x = 1\nx = 2\n',
            '#* unclosed block comment\n',
            'print(undefined_name)\n',
        ],
    ),
    'hyperbeexs81054': (
        'hyperbee.xs',
        'XS expression-tree scripting language with implicit expression returns, foreach/switch/lambdas, and LINQ / CPython WASI',
        'https://github.com/Stillpoint-Software/hyperbee.xs',
        [
            (
                'var array = new int[] { 1, 2, 3 };\n'
                'var x = 0;\n'
                'foreach (var item in array) {\n'
                '    x += item;\n'
                '}\n'
                'x + 36;\n',
                '42',
            ),
            (
                'var nums = new int[] { 2, 5, 8, 11 };\n'
                'var res = nums.Where(n => n > 4).Select(n => n * 2).Sum();\n'
                'var label = res switch {\n'
                '    48 => "forty-eight",\n'
                '    _ => "other"\n'
                '};\n'
                '$"{label}:{res}";\n',
                'forty-eight:48',
            ),
            (
                'var c = if (true) { 40; } else { 0; };\n'
                'for (var i = 0; i < 3; i++) {\n'
                '    c = c + i;\n'
                '}\n'
                'Console.WriteLine(c);\n',
                '43\n',
            ),
            (
                emit_hyperbeexs('head\n"q"\\__INSERT_TABLE__').replace(D, 'XS'),
                'head\n"q"\\XS',
            ),
        ],
        [
            'var x = ;\n',
            '"unterminated string;\n',
            'missing_var + 1;\n',
        ],
    ),
    'ylang81054': (
        'ylang',
        'C-like and Pythonic dynamic language with top-level/main execution, classes, closures, {expr} interpolation, and json/math / CPython WASI',
        'https://github.com/jman-9/ylang',
        [
            (
                'fn fib(n) {\n'
                '    if (n <= 1) return n;\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'for (i = 0; i < 7; i++) {\n'
                '    print("{fib(i)} ");\n'
                '}\n'
                'println("");\n',
                '0 1 1 2 3 5 8 \n',
            ),
            (
                'class Player {\n'
                '    _name = "";\n'
                '    _hp = 100;\n'
                '    fn Player(name, hp) { _name = name; _hp = hp; }\n'
                '    fn damage(amount) { _hp -= amount; }\n'
                '    fn status() { println("{_name}:{_hp}"); }\n'
                '}\n'
                'include json;\n'
                'fn main() {\n'
                '    d = json.parse(\'{{"name":"Ada","hp":80}}\');\n'
                '    p = Player(d["name"], d["hp"]);\n'
                '    p.damage(15);\n'
                '    p.status();\n'
                '}\n',
                'Ada:65\n',
            ),
            (
                'fn make_adder(k) {\n'
                '    fn add(x) { return x + k; }\n'
                '    return add;\n'
                '}\n'
                'f = make_adder(10);\n'
                'println(f(32) > 40 ? "big" : "small");\n',
                'big\n',
            ),
            (
                emit_ylang('braces {} \\ " __INSERT_TABLE__').replace(D, 'YL'),
                'braces {} \\ " YL',
            ),
        ],
        [
            'x = 1\n',
            'println("{unclosed");\n',
            'println(not_defined);\n',
        ],
    ),
    'projectabyss81054': (
        'ProjectAbyss',
        'AbyssLang statically-typed systems language with structs, enums, tuple returns, try/catch, and string+number concat / CPython WASI',
        'https://github.com/AbrorPatidinov/ProjectAbyss',
        [
            (
                'struct Weapon {\n'
                '    int damage;\n'
                '    str name;\n'
                '}\n'
                'void main() {\n'
                '    Weapon sword = stack(Weapon, "sword");\n'
                '    sword.damage = 50;\n'
                '    sword.name = "Excalibur";\n'
                '    str report = sword.name + ":" + sword.damage;\n'
                '    print(report);\n'
                '}\n',
                'Excalibur:50\n',
            ),
            (
                'int even_sum(int n);\n'
                'int odd_sum(int n) {\n'
                '    if (n <= 0) { return 0; }\n'
                '    return n + even_sum(n - 1);\n'
                '}\n'
                'int even_sum(int n) {\n'
                '    if (n <= 0) { return 0; }\n'
                '    return n + odd_sum(n - 1);\n'
                '}\n'
                'void main() {\n'
                '    print(even_sum(6));\n'
                '}\n',
                '21\n',
            ),
            (
                'void main() {\n'
                '    try {\n'
                '        throw "bad-input";\n'
                '    } catch (e) {\n'
                '        print("caught:" + e);\n'
                '    }\n'
                '}\n',
                'caught:bad-input\n',
            ),
            (
                emit_projectabyss('abyss\n__INSERT_TABLE__\n').replace(D, 'OK'),
                'abyss\nOK\n',
            ),
        ],
        [
            'int helper() { return 1; }\n',
            'void main() { int x = "wrong"; }\n',
            'void main() { throw "uncaught"; }\n',
        ],
    ),
    'sorayunara81054': (
        'sorayunara',
        'Typed systems/actor language (.sora) with structs, Option/Result pattern matching, channels, pipelines |>, and print / CPython WASI',
        'https://github.com/Sorayunara/sorayunara',
        [
            (
                'import std.io\n'
                'import std.channel\n'
                'struct Msg { id: Int, payload: String }\n'
                'async fn worker(ch: Channel<Msg>) -> Int {\n'
                '    let m = ch.recv()\n'
                '    match m {\n'
                '        Option::Some(data) => {\n'
                '            print("recv:" + data.id.to_string() + ":" + data.payload)\n'
                '        },\n'
                '        Option::None => {\n'
                '            print("empty")\n'
                '        }\n'
                '    }\n'
                '    return 0\n'
                '}\n'
                'fn main() -> Int {\n'
                '    let ch: Channel<Msg> = channel::new(8)\n'
                '    ch.send(Msg { id: 7, payload: "ok" })\n'
                '    worker(ch)\n'
                '    return 0\n'
                '}\n',
                'recv:7:ok\n',
            ),
            (
                'fn mul2(x: Int) -> Int { return x * 2 }\n'
                'fn add3(x: Int, k: Int) -> Int { return x + k }\n'
                'fn main() -> Int {\n'
                '    v := 10 |> mul2 |> add3(5)\n'
                '    print(v.to_string())\n'
                '    return 0\n'
                '}\n',
                '25\n',
            ),
            (
                'fn main() -> Int {\n'
                '    let total = 0\n'
                '    for i in 1..6 {\n'
                '        total += i\n'
                '    }\n'
                '    print(total.to_string())\n'
                '    return 0\n'
                '}\n',
                '15\n',
            ),
            (
                emit_sorayunara('sora\n__INSERT_TABLE__\n').replace(D, 'SORA'),
                'sora\nSORA\n',
            ),
        ],
        [
            'fn helper() -> Int { return 1 }\n',
            'fn main() -> Int { let x = }\n',
            'fn main() -> Int { print(missing) return 0 }\n',
        ],
    ),
    'ratchetlang81054': (
        'Ratchet-lang',
        'Strongly-typed imperative language with module headers, structs/methods, in/inout borrows, inline/heap arrays, runes, and echo / CPython WASI',
        'https://github.com/Jamesinvi/Ratchet-lang',
        [
            (
                'module main;\n'
                'struct Point { int x; int y; }\n'
                'fn null move(inout Point p, int dx, int dy) {\n'
                '    p.x = p.x + dx;\n'
                '    p.y = p.y + dy;\n'
                '}\n'
                'fn int sum(in Point p) {\n'
                '    return p.x + p.y;\n'
                '}\n'
                'fn bool program() {\n'
                '    Point pt;\n'
                '    pt.x = 1;\n'
                '    pt.y = 2;\n'
                '    move(inout pt, 3, 4);\n'
                '    echo(sum(in pt));\n'
                '    return false;\n'
                '}\n',
                '10\n',
            ),
            (
                'module main;\n'
                'fn bool program() {\n'
                '    int[3] local;\n'
                '    local[0] = 7;\n'
                '    int[3] copy = local;\n'
                '    copy[0] = 42;\n'
                '    echo(local[0]);\n'
                '    int[]& heap = new int[2]&;\n'
                '    heap[0] = 9;\n'
                '    heap.add(11);\n'
                '    echo(heap.length);\n'
                '    echo(heap[2]);\n'
                '    return false;\n'
                '}\n',
                '7\n3\n11\n',
            ),
            (
                'module main;\n'
                'use std_string;\n'
                'fn bool program() {\n'
                '    String g;\n'
                '    g.characters = new rune[0]&;\n'
                "    g.characters.add('h');\n"
                "    g.characters.add('i');\n"
                '    echo(g.length());\n'
                '    echo(g.charAt(1));\n'
                '    return false;\n'
                '}\n',
                '2\ni\n',
            ),
            (
                emit_ratchetlang('ratchet\n__INSERT_TABLE__\n').replace(D, 'RC'),
                'ratchet\nRC\n',
            ),
        ],
        [
            ' module main;\nfn bool program() { return false; }\n',
            'module main;\nfn bool program() {\n    int[]& a = new int[2]&;\n    echo(a[5]);\n    return false;\n}\n',
            'module main;\nfn int nope() { return 1; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81054a.py', k], tests, ref)
