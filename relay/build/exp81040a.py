D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_cstr(s, esc_braces=False):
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
        elif esc_braces and ch == '{':
            out.append('\\{')
        elif esc_braces and ch == '}':
            out.append('\\}')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _split_raw_lf(raw, lang_name):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError(f'{lang_name} wrapper requires trailing LF')
    return raw[:-1].split(D)


def emit_crabby(raw):
    left, right = _split_raw_lf(raw, 'Crabby')
    prog = f'print("{_esc_cstr(left)}{D}{_esc_cstr(right)}")\n'
    return _make_source(raw, prog, 'crabby81040')


def emit_botscript(raw):
    left, right = _split_raw_lf(raw, 'BotScript')
    prog = f'?bs 0.2\nconsole.log("{_esc_cstr(left)}{D}{_esc_cstr(right)}");\n'
    return _make_source(raw, prog, 'botscript81040')


def emit_mylo(raw):
    left, right = _split_raw_lf(raw, 'Mylo')
    prog = f'print("{_esc_cstr(left)}{D}{_esc_cstr(right)}")\n'
    return _make_source(raw, prog, 'mylolang81040')


def emit_pergyra(raw):
    left, right = _split_raw_lf(raw, 'Pergyra')
    prog = f'func Main() -> Void {{\n    Log("{_esc_cstr(left)}{D}{_esc_cstr(right)}");\n}}\n'
    return _make_source(raw, prog, 'pergyralang81040')


def emit_hhy(raw):
    left, right = _split_raw_lf(raw, 'HHY')
    prog = f'"{_esc_cstr(left, esc_braces=True)}{D}{_esc_cstr(right, esc_braces=True)}" |> print\n'
    return _make_source(raw, prog, 'hhyvm81040')


def emit_cufet(raw):
    left, right = _split_raw_lf(raw, 'Cufet')
    prog = f'State "{_esc_cstr(left, esc_braces=True)}{D}{_esc_cstr(right, esc_braces=True)}".\n'
    return _make_source(raw, prog, 'cufet81040')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'crabby81040': emit_crabby,
    'botscript81040': emit_botscript,
    'mylolang81040': emit_mylo,
    'pergyralang81040': emit_pergyra,
    'hhyvm81040': emit_hhy,
    'cufet81040': emit_cufet,
}

SPECS = {
    'crabby81040': (
        'crabby',
        'Pythonic and Rust-hybrid multi-paradigm language (let/var, pub def, arrays, range, match/case) / CPython WASI',
        'https://github.com/crabby-lang/crabby',
        [
            (
                'let numbers: [Int] = [10, 20, 30, 40]\n'
                'var sum = numbers[0] + numbers[3] * 2\n'
                'if sum > 80 {\n'
                '    print(sum - 5)\n'
                '} else {\n'
                '    print(0)\n'
                '}\n',
                '85\n',
            ),
            (
                'pub def fact(n) {\n'
                '    if n <= 1 {\n'
                '        return 1\n'
                '    }\n'
                '    return n * fact(n - 1)\n'
                '}\n'
                'var total = 0\n'
                'for i in range(5) {\n'
                '    total = total + fact(i)\n'
                '}\n'
                'print(total)\n',
                '34\n',
            ),
            (
                'for n in range(6) {\n'
                '    match n {\n'
                '        case 1 | 3 | 5 => print("odd"),\n'
                '        case 0 => print("zero"),\n'
                '        case _ => print("even"),\n'
                '    }\n'
                '}\n',
                'zero\nodd\neven\nodd\neven\nodd\n',
            ),
            (
                emit_crabby('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'print("unclosed\n',
            'let x = 10 / 0\nprint(x)\n',
            'print(missing_var)\n',
            'let x = 1\nx = 2\n',
        ],
    ),
    'botscript81040': (
        'botscript',
        'Typed capability-tracked TypeScript superset (type unions, pure/uses, exhaustive match, Result/?, test/assert) / CPython WASI',
        'https://github.com/marcelofarias/botscript',
        [
            (
                '?bs 0.2\n'
                'type Shape = Circle { r: number } | Square { side: number }\n'
                'fn area(s: Shape) -> number = match s {\n'
                '  Circle { r } -> 3 * r * r\n'
                '  Square { side } -> side * side\n'
                '}\n'
                'let c = Circle { r: 4 }\n'
                'let sq = Square { side: 5 }\n'
                'console.log(`c=${area(c)},sq=${area(sq)}`)\n',
                'c=48,sq=25\n',
            ),
            (
                '?bs 0.1\n'
                'fn parsePositive(n: number) -> Result<number, string> {\n'
                '  if n <= 0 { return err("non-positive") }\n'
                '  return ok(n * 2)\n'
                '}\n'
                'fn compute(x: number) -> Result<number, string> {\n'
                '  let v = parsePositive(x)?\n'
                '  return ok(v + 1)\n'
                '}\n'
                'fn show(r: Result<number, string>) uses { io } -> number {\n'
                '  match r {\n'
                '    ok { value } -> console.log(`OK:${value}`)\n'
                '    err { error } -> console.log(`ERR:${error}`)\n'
                '  }\n'
                '  return 0\n'
                '}\n'
                'show(compute(10))\n'
                'show(compute(-3))\n',
                'OK:21\nERR:non-positive\n',
            ),
            (
                '?bs 0.1\n'
                'fn norm(a: number, b: number) -> number = pure {\n'
                '  a * a + b * b\n'
                '}\n'
                'test "norm pythagorean" {\n'
                '  assert norm(3, 4) == 25\n'
                '}\n'
                'console.log(`norm=${norm(3, 4)}`)\n',
                'norm=25\n',
            ),
            (
                emit_botscript('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '?bs 0.1\nlet x = null\nconsole.log(x)\n',
            '?bs 0.1\ntry { console.log("x") } catch (e) {}\n',
            '?bs 0.1\nfn bad() -> number = pure { console.log("hi"); 1 }\nbad()\n',
            '?bs 0.2\ntype T = A { x: number } | B { y: number }\nfn f(t: T) -> number = match t { A { x } -> x }\n',
        ],
    ),
    'mylolang81040': (
        'mylo-lang',
        'Statically-typed VM language (explicit types, [a...b] ranges, fn/ret, forever/break, region/clear arenas, f-strings) / CPython WASI',
        'https://github.com/bl1tmaps/mylo-lang',
        [
            (
                'fn fib(n: i32) -> i32 {\n'
                '  if (n < 2) {\n'
                '    ret n\n'
                '  }\n'
                '  ret fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'result: i32 = fib(10)\n'
                'print(f"result : {result}")\n',
                'result : 55\n',
            ),
            (
                'a: i32[] = [0...5]\n'
                'print(a)\n'
                'i: i32 = 0\n'
                'sum: i32 = 0\n'
                'forever {\n'
                '  if (i > 5) {\n'
                '    break\n'
                '  }\n'
                '  sum = sum + a[i]\n'
                '  i = i + 1\n'
                '}\n'
                'print(f"sum={sum}")\n',
                '[0, 1, 2, 3, 4, 5]\nsum=15\n',
            ),
            (
                'region cache\n'
                'cache::data: i32[] = [10, 20, 30]\n'
                'print(cache::data[0] + cache::data[2])\n'
                'clear cache\n'
                'region {\n'
                '  tmp: i32 = 7\n'
                '  print(tmp * 6)\n'
                '}\n',
                '40\n42\n',
            ),
            (
                emit_mylo('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'region cache\ncache::x: i32 = 5\nclear cache\nprint(cache::x)\n',
            'region { tmp: i32 = 1 }\nprint(tmp)\n',
            'print("unclosed\n',
            'x: i32 = 10 / 0\nprint(x)\n',
        ],
    ),
    'pergyralang81040': (
        'PergyraLang',
        'Intent-oriented systems language (func Main/Add, let/var, while/if, MapNew/ListNew/QueueNew/Array/Slice, Log) / CPython WASI',
        'https://github.com/srtdog64/PergyraLang',
        [
            (
                'func Add(a: Int, b: Int) -> Int {\n'
                '    return a + b;\n'
                '}\n'
                'func Main() -> Void {\n'
                '    let name: String = "Pergyra";\n'
                '    var i = 0;\n'
                '    while i < 2 {\n'
                '        Log("Hello, " + name + "!");\n'
                '        i = i + 1;\n'
                '    }\n'
                '    Log(Add(3, 4));\n'
                '}\n',
                'Hello, Pergyra!\nHello, Pergyra!\n7\n',
            ),
            (
                'func Fib(n: Int) -> Int {\n'
                '    if n <= 1 {\n'
                '        return n;\n'
                '    }\n'
                '    return Fib(n - 1) + Fib(n - 2);\n'
                '}\n'
                'func Main() -> Void {\n'
                '    Log(Fib(10));\n'
                '}\n',
                '55\n',
            ),
            (
                'func Main() -> Void {\n'
                '    var table: HashMap<String, Int> = MapNew();\n'
                '    MapSet(table, "key", 42);\n'
                '    Log(MapGet(table, "key"));\n'
                '    var items: List<Int> = ListNew();\n'
                '    ListPush(items, 10);\n'
                '    Log(ListGet(items, 0));\n'
                '    var pending: Queue<Int> = QueueNew();\n'
                '    QueuePush(pending, 1);\n'
                '    Log(QueuePop(pending));\n'
                '    let values: Array<Int> = [1, 2, 3];\n'
                '    let view: Slice<Int> = values.Slice(0, 2);\n'
                '    let owned: Array<Int> = SliceCopy(view);\n'
                '    Log(ArrayLength(owned));\n'
                '}\n',
                '42\n10\n1\n2\n',
            ),
            (
                emit_pergyra('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'func Foo() -> Void { Log("hi"); }\n',
            'func Main() -> Void { let x = 1; x = 2; }\n',
            'func Main() -> Void { Log("oops); }\n',
            'func Main() -> Void { var l = ListNew(); Log(ListGet(l, 0)); }\n',
        ],
    ),
    'hhyvm81040': (
        'hhy-vm',
        'Flow-first system scripting language (|> pipelines, closures, map/where/sort_by/take, units, {interp}, print) / CPython WASI',
        'https://github.com/hh696-wq/hhy-vm',
        [
            (
                'let language = "HHY"\n'
                '["Flow", "Pipe", "System"]\n'
                '    |> map { word -> "{language}: {word}" }\n'
                '    |> print\n',
                '["HHY: Flow", "HHY: Pipe", "HHY: System"]\n',
            ),
            (
                'let items = [\n'
                '    { name: "alpha", mem: 512mib },\n'
                '    { name: "beta", mem: 2gb },\n'
                '    { name: "gamma", mem: 1536mib }\n'
                ']\n'
                'items\n'
                '    |> where { p -> p.mem > 1gb }\n'
                '    |> sort_by({ order: "desc" }) { p -> p.mem }\n'
                '    |> map { p -> p.name }\n'
                '    |> take(1)\n'
                '    |> print\n',
                '["beta"]\n',
            ),
            (
                'let lines = ["INFO start", "ERROR disk", "ERROR net", "WARN low"]\n'
                'lines\n'
                '    |> where { line -> contains(line, "ERROR") }\n'
                '    |> map { line -> "!" + line }\n'
                '    |> print\n',
                '["!ERROR disk", "!ERROR net"]\n',
            ),
            (
                emit_hhy('a"b\\c\nd{}e\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd{}e\nZ\n',
            ),
        ],
        [
            'missing |> print\n',
            '"abc |> print\n',
            'let x = 10unknown\nx |> print\n',
            '(10 / 0) |> print\n',
        ],
    ),
    'cufet81040': (
        'Cufet',
        'Natural-language statically-typed prose language (Define/becomes, series/map, For each, If/Otherwise, Bind/cast, Try, State) / CPython WASI',
        'https://github.com/zenOfBass/Cufet',
        [
            (
                'For each counter in the range 1 to 15, repeat:\n'
                '    If the counter % 15 is 0, state "FizzBuzz".\n'
                '    Otherwise if the counter % 3 is 0, state "Fizz".\n'
                '    Otherwise if the counter % 5 is 0, state "Buzz".\n'
                '    Otherwise, state the counter.\n'
                'Done.\n',
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
            ),
            (
                'Define the scores as a series with (92, 85, 71, 88).\n'
                'Define total as 0.\n'
                'For each score in the scores, repeat:\n'
                '    The total becomes the total + the score.\n'
                'Done.\n'
                'Define the average as the total / the number of the scores.\n'
                'State the average.\n',
                '84\n',
            ),
            (
                'Bind number to factorial, given (the number n):\n'
                '    If n is less than 2, return 1.\n'
                '    Return n * cast factorial on (n - 1).\n'
                'Done.\n'
                'State cast factorial on (6).\n',
                '720\n',
            ),
            (
                emit_cufet('a"b\\c\nd{}e\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd{}e\nZ\n',
            ),
        ],
        [
            'For each i in the range 1 to 3, repeat:\n    State i.\n',
            'State unknown_var.\n',
            'State 10 / 0.\n',
            'State "unterminated.\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81040a.py', k], tests, ref)
