"""Build registration & wrappers for exp810/a09 (7 languages)."""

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


def _esc_c(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_grayscale(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Grayscale wrapper requires trailing LF')
    lines = ['fn main() {']
    for ln in raw[:-1].split('\n'):
        esc = _esc_c(ln).replace('${', '\\${')
        lines.append(f'    println("{esc}")')
    lines.append('}')
    return _make_source(raw, '\n'.join(lines) + '\n', 'grayscale81009')


def emit_cambra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cambra wrapper requires trailing LF')
    lines = ['import std::io::stdout']
    for ln in raw[:-1].split('\n'):
        lines.append(f'stdout::writeln("{_esc_c(ln)}")')
    return _make_source(raw, '\n'.join(lines) + '\n', 'cambra81009')


def emit_proxpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ProXPL wrapper requires trailing LF')
    lines = [f'print("{_esc_c(ln)}");' for ln in raw[:-1].split('\n')]
    return _make_source(raw, '\n'.join(lines) + '\n', 'proxpl81009')


def emit_evilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Evilang wrapper requires trailing LF')
    lines = [f'println("{_esc_c(ln)}");' for ln in raw[:-1].split('\n')]
    return _make_source(raw, '\n'.join(lines) + '\n', 'evilang81009')


def emit_cgil(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    esc = _esc_c(raw).replace('\n', '\\n')
    code = (
        'pact <stdio.h>;'
        'conjure spell putchar(mark32 c) -> mark32;'
        'spell main() -> mark16 {'
        f'scroll s = "{esc}";'
        'mark32 i = 0;'
        'whirl (s.ptr[i] != 0) { putchar(cast<mark32>(s.ptr[i])); i++; }'
        'yield 0;'
        '}\n'
    )
    return _make_source(raw, code, 'cgil81009')


def emit_pine(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    esc = _esc_c(raw).replace('\n', '\\n')
    code = (
        'alien "c" fn pine_print(s: str) -> i32\n'
        'fn main() -> i32 {\n'
        f'    pine_print("{esc}")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, code, 'pine81009')


def emit_cpe(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CPE-Lang wrapper requires trailing LF')
    lines = [f'show "{_esc_c(ln)}"' for ln in raw[:-1].split('\n')]
    return _make_source(raw, '\n'.join(lines) + '\n', 'cpe81009')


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
    'grayscale81009': emit_grayscale,
    'cambra81009': emit_cambra,
    'proxpl81009': emit_proxpl,
    'evilang81009': emit_evilang,
    'cgil81009': emit_cgil,
    'pine81009': emit_pine,
    'cpe81009': emit_cpe,
}

# --- Positive Controls ---

_GRAYSCALE_TASKS = (
    'const Task struct {\n'
    '    title string\n'
    '    done bool\n'
    '    fn describe(self Task) -> string {\n'
    '        if self.done {\n'
    '            return "[x] ${self.title}"\n'
    '        } otherwise {\n'
    '            return "[ ] ${self.title}"\n'
    '        }\n'
    '    }\n'
    '}\n'
    'fn finish(&task Task) {\n'
    '    task.done = true\n'
    '}\n'
    'fn main() {\n'
    '    mut tasks [Task] = {\n'
    '        Task{title: "Fix parser bug", done: false},\n'
    '        Task{title: "Write docs", done: false},\n'
    '        Task{title: "Ship release", done: false}\n'
    '    }\n'
    '    finish(tasks[0])\n'
    '    for_each task in tasks {\n'
    '        println(task.describe())\n'
    '    }\n'
    '}\n'
)

_GRAYSCALE_ARITH = (
    'fn fact(n int) -> int {\n'
    '    if n <= 1 {\n'
    '        return 1\n'
    '    }\n'
    '    return n * fact(n - 1)\n'
    '}\n'
    'fn main() {\n'
    '    mut nums [int] = {2, 4, 6}\n'
    '    mut mask = 13 bit_and 11\n'
    '    mut xored = 10 bit_xor 6\n'
    '    mut ok = 5 not_in nums\n'
    '    println("fact=${fact(5)} mask=${mask} xor=${xored} ok=${ok}")\n'
    '}\n'
)

_GRAYSCALE_MUT = (
    'fn main() {\n'
    '    mut xs [int] = {10, 20, 30}\n'
    '    xs[1] = xs[0] + xs[2]\n'
    '    mut total = 0\n'
    '    for_each v in xs {\n'
    '        total = total + v\n'
    '    }\n'
    '    println(total)\n'
    '}\n'
)

_CAMBRA_JOIN = (
    'import std::io::stdout\n'
    'products = [\n'
    '    (sku="espresso", price=3),\n'
    '    (sku="latte", price=5),\n'
    ']\n'
    'orders = [\n'
    '    (sku="espresso", qty=2),\n'
    '    (sku="latte", qty=4),\n'
    '    (sku="espresso", qty=1),\n'
    ']\n'
    'revenue = sum([p.price * o.qty for p in products for o in orders if p.sku == o.sku])\n'
    'stdout::writeln("rev=" + str(revenue))\n'
)

_CAMBRA_RESTRICT = (
    'import std::io::stdout\n'
    'items = [\n'
    '    (id=1, time=5),\n'
    '    (id=2, time=12),\n'
    '    (id=3, time=8),\n'
    ']\n'
    'early = items.restrict(\\o -> o.time < 10)\n'
    'for item in early:\n'
    '    if item.id == 3:\n'
    '        stdout::writeln("hit:" + str(item.time))\n'
    '    else:\n'
    '        stdout::writeln("item:" + str(item.id))\n'
)

_CAMBRA_COMP = (
    'import std::io::stdout\n'
    'nums = [1, 2, 3, 4, 5, 6]\n'
    'evens_sq = [x * x for x in nums if x % 2 == 0]\n'
    'stdout::writeln(str(len(evens_sq)) + ":" + str(sum(evens_sq)))\n'
)

_PROXPL_FIB = (
    'func fibonacci(n) {\n'
    '    if (n <= 1) return n;\n'
    '    return fibonacci(n - 1) + fibonacci(n - 2);\n'
    '}\n'
    'func main() {\n'
    '    for (let i = 0; i < 6; i = i + 1) {\n'
    '        print("fib(" + to_string(i) + ")=" + to_string(fibonacci(i)));\n'
    '    }\n'
    '}\n'
    'main();\n'
)

_PROXPL_TENSOR = (
    'func tensor_demo() {\n'
    '    let matrix = [[1, 2], [3, 4]];\n'
    '    let identity = [[1, 0], [0, 1]];\n'
    '    let result = matrix @ identity;\n'
    '    print(result);\n'
    '    let v1 = [1, 2, 3];\n'
    '    let v2 = [4, 5, 6];\n'
    '    let dot = v1 @ v2;\n'
    '    print(`dot=${dot}`);\n'
    '}\n'
    'tensor_demo();\n'
)

_PROXPL_COLL = (
    'use std.math;\n'
    'let items = [1, 2];\n'
    'push(items, 3);\n'
    'let user = {"name": "Alice", "age": 30};\n'
    'user["role"] = to_upper("dev");\n'
    'let parts = split("a-b-c", "-");\n'
    'print(user["role"] + ":" + to_string(length(items)) + ":" + parts[1] + ":" + to_string(std.math.sqrt(144)));\n'
)

_EVILANG_STATE = (
    'fn useState(default) {\n'
    '    let value = default;\n'
    '    fn returner(name) {\n'
    '        if (name == "get") {\n'
    '            return get;\n'
    '        } else if (name == "set") {\n'
    '            return set;\n'
    '        }\n'
    '        fn get() { return value; }\n'
    '        fn set(nval) { value = nval; }\n'
    '    }\n'
    '    return returner;\n'
    '}\n'
    'let state = useState(10);\n'
    'let getX = state("get");\n'
    'let setX = state("set");\n'
    'println(getX());\n'
    'setX(getX() + 32);\n'
    'println(getX());\n'
    'setX(-13);\n'
    'println(getX());\n'
)

_EVILANG_FOR = (
    'for({\n'
    '    let i = 1;\n'
    '    let j = 2;\n'
    '    i += j;\n'
    '}; i <= 6; {\n'
    '    i += 1;\n'
    '    j *= 2;\n'
    '}) {\n'
    '    println(i, ",", j);\n'
    '}\n'
)

_EVILANG_VEC = (
    'let v = Vector::from_exec_n(5, fn _(i) { return i + 1; });\n'
    'assert(v.equals(Vector::from(1, 2, 3, 4, 5)), "from_exec_n");\n'
    'v.map_inline(fn _(val, idx) { return val * idx; });\n'
    'let total = v.reduce(0, fn _(acc, val) { return acc + val; });\n'
    'v.insert(1, 99);\n'
    'let removed = v.remove(1);\n'
    'println("sum=", total, ",rem=", removed);\n'
)

_CGIL_TYPESTATE = (
    'pact <stdio.h>;\n'
    'conjure spell putchar(mark32 c) -> mark32;\n'
    'rank DiskError { Timeout, Fault }\n'
    'sigil Disk {\n'
    '    stance Idle;\n'
    '    stance Busy;\n'
    '    mark16 sectors;\n'
    '}\n'
    'spell print_s(scroll msg) -> abyss {\n'
    '    fore (mark16 i = 0; i < msg.len; i++) {\n'
    '        putchar(cast<mark32>(msg.ptr[i]));\n'
    '    }\n'
    '}\n'
    'spell work(own sigil* Disk:Idle d) -> (sigil* Disk, mark16 | ruin<DiskError>) {\n'
    '    destined {\n'
    '        d = Disk:Idle;\n'
    '    }\n'
    '    d = Disk:Busy;\n'
    '    if (d->sectors > 100) {\n'
    '        yield (d, ruin(DiskError::Timeout));\n'
    '    }\n'
    '    yield (d, d->sectors * 2);\n'
    '}\n'
    'spell main() -> mark16 {\n'
    '    sigil* Disk:Idle d;\n'
    '    d = Disk:Idle;\n'
    '    d->sectors = 21;\n'
    '    d <~ divine work(own &d) {\n'
    '        (ctrl) => {\n'
    '            ctrl = Disk:Idle;\n'
    '            print_s("OK\\n");\n'
    '        }\n'
    '        (ctrl, ruin<DiskError::Timeout>) => {\n'
    '            print_s("TO\\n");\n'
    '        }\n'
    '        (ctrl, ruin err) => {\n'
    '            print_s("ERR\\n");\n'
    '        }\n'
    '    }\n'
    '    yield 0;\n'
    '}\n'
)

_CGIL_OMEN = (
    'pact <stdio.h>;\n'
    'conjure spell putchar(mark32 c) -> mark32;\n'
    'rank IOErr { Bad }\n'
    'sigil Dev { stance Ready; mark16 code; }\n'
    'spell fail_if(mark16 v) -> mark16 | ruin<IOErr> {\n'
    '    if (v < 0) {\n'
    '        yield ruin(IOErr::Bad);\n'
    '    }\n'
    '    yield v + 10;\n'
    '}\n'
    'spell step(own sigil* Dev:Ready d, mark16 v) -> (sigil* Dev, mark16 | ruin<IOErr>) {\n'
    '    destined {\n'
    '        putchar(68);\n'
    '    }\n'
    '    mark16 r = fail_if(v)?;\n'
    '    yield (d, r);\n'
    '}\n'
    'spell main() -> mark16 {\n'
    '    sigil* Dev:Ready d;\n'
    '    d = Dev:Ready;\n'
    '    d <~ divine step(own &d, -1) {\n'
    '        (x) => { putchar(79); }\n'
    '        (x, ruin<IOErr::Bad>) => { putchar(66); }\n'
    '    }\n'
    '    putchar(10);\n'
    '    yield 0;\n'
    '}\n'
)

_CGIL_LEGION = (
    'pact <stdio.h>;\n'
    'conjure spell putchar(mark32 c) -> mark32;\n'
    'legion Particle { mark16 pos_x; mark16 vel; }\n'
    'spell inc(mark16 x, mark16 d) -> mark16 { yield x + d; }\n'
    'spell dbl(mark16 x) -> mark16 { yield x * 2; }\n'
    'spell main() -> mark16 {\n'
    '    deck[4] Particle swarm;\n'
    '    fore (mark16 i = 0; i < 4; i++) {\n'
    '        swarm[i].pos_x = i ~> inc(1) ~> dbl();\n'
    '        if (i == 1) { surge; }\n'
    '        if (i == 3) { shatter; }\n'
    '        putchar(48 + cast<mark32>(swarm[i].pos_x));\n'
    '    }\n'
    '    putchar(10);\n'
    '    yield 0;\n'
    '}\n'
)

_PINE_FIB = (
    'use io\n'
    'fn fib(n: i32) -> i32 {\n'
    '    if n <= 1 {\n'
    '        return n\n'
    '    }\n'
    '    return fib(n - 1) + fib(n - 2)\n'
    '}\n'
    'fn main() -> i32 {\n'
    '    let i = 0\n'
    '    while i < 6 {\n'
    '        io.println(fib(i))\n'
    '        i = i + 1\n'
    '    }\n'
    '    return 0\n'
    '}\n'
)

_PINE_ALIEN = (
    'alien "c" fn pine_print(s: str) -> i32\n'
    'fn is_even(n: i32) -> bool {\n'
    '    return n % 2 == 0\n'
    '}\n'
    'fn main() -> i32 {\n'
    '    let a = "hello"\n'
    '    let b = "world"\n'
    '    let diff = if a != b { 1 } else { 0 }\n'
    '    if is_even(10) && diff == 1 {\n'
    '        pine_print("even+diff\\n")\n'
    '    } else {\n'
    '        pine_print("no\\n")\n'
    '    }\n'
    '    return 0\n'
    '}\n'
)

_PINE_TYPES = (
    'use io\n'
    'fn main() -> i32 {\n'
    '    let x: i64 = 7\n'
    '    let y: i32 = 6\n'
    '    let msg: str = "prod="\n'
    '    io.print(msg)\n'
    '    io.println(x * y)\n'
    '    return 0\n'
    '}\n'
)

_CPE_LOOP = (
    'set count as int to 0\n'
    'set acc as int to 1\n'
    'while count < 4 do\n'
    '    set count to count + 1\n'
    '    set acc to acc * count\n'
    '    show acc\n'
    'end\n'
)

_CPE_IF = (
    'set a as int to (2 + 3) * 4\n'
    'set b as int to 100 / 5 - 10\n'
    'if a > b then\n'
    '    show "big:"\n'
    '    show a - b\n'
    'else\n'
    '    show "small"\n'
    'end\n'
)

_CPE_STR = (
    'set name as string to "Hello" + " " + "CPE"\n'
    'set ok as int to 10 == 5 + 5\n'
    'show name\n'
    'show ok\n'
)

SPECS = {
    'grayscale81009': (
        'grayscale',
        'Statically-typed language with const/mut, structs, &mut refs, otherwise, for_each, ${...} interpolation / CPython WASI',
        'https://github.com/grayscale-lang/grayscale',
        [
            (_GRAYSCALE_TASKS, '[x] Fix parser bug\n[ ] Write docs\n[ ] Ship release\n'),
            (_GRAYSCALE_ARITH, 'fact=120 mask=9 xor=12 ok=true\n'),
            (_GRAYSCALE_MUT, '80\n'),
            (emit_grayscale('a"b\\c\nd\n${x}\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\n${x}\nZ\n'),
        ],
        [
            'fn helper() { println("no main") }\n',
            'fn main() { println(missing_var) }\n',
            'fn main() { println("unclosed) }\n',
        ],
    ),
    'cambra81009': (
        'cambra',
        'Pythonic CHL dataflow language with records, comprehensions, lambdas, .restrict, for/if-else, stdout::writeln / CPython WASI',
        'https://github.com/cambra-dev/cambra',
        [
            (_CAMBRA_JOIN, 'rev=29\n'),
            (_CAMBRA_RESTRICT, 'item:1\nhit:8\n'),
            (_CAMBRA_COMP, '3:56\n'),
            (emit_cambra('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'import std::io::stdout\nstdout::writeln(unknown_var)\n',
            'import std::io::stdout\nfor x in [1, 2]\n    stdout::writeln(str(x))\n',
            'import std::io::stdout\nstdout::writeln("unterminated)\n',
        ],
    ),
    'proxpl81009': (
        'ProXPL',
        'Multi-paradigm language with func, let, lists/dicts, @ tensor dot/matmul, templates, and print() / CPython WASI',
        'https://github.com/ProgrammerKR/ProXPL',
        [
            (_PROXPL_FIB, 'fib(0)=0\nfib(1)=1\nfib(2)=1\nfib(3)=2\nfib(4)=3\nfib(5)=5\n'),
            (_PROXPL_TENSOR, '<tensor 2x2>\ndot=32\n'),
            (_PROXPL_COLL, 'DEV:3:b:12\n'),
            (emit_proxpl('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'print(1 + 2)\n',
            'let x = [[1, 2]] @ [[1], [2], [3]];\n',
            'let a = 10 / 0;\n',
        ],
    ),
    'evilang81009': (
        'evilang',
        'JS-like language with fn closures, let, +=/*=, for/while/do-while, Vector class/methods, assert, println / CPython WASI',
        'https://github.com/aryan-programmer/evilang',
        [
            (_EVILANG_STATE, '10\n42\n-13\n'),
            (_EVILANG_FOR, '3,2\n4,4\n5,8\n6,16\n'),
            (_EVILANG_VEC, 'sum=40,rem=99\n'),
            (emit_evilang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'assert(false, "boom");\n',
            'let x = unknown_var;\n',
            'let v = Vector::from(1); println(v.get(5));\n',
        ],
    ),
    'cgil81009': (
        'Cgil-Lang-Prototype',
        'Typestate systems language with sigil/stance, own/divine, destined RAII, rank/ruin/?, legion SoA, ~> weave / CPython WASI',
        'https://github.com/widuruwana/Cgil-Lang-Prototype',
        [
            (_CGIL_TYPESTATE, 'OK\n'),
            (_CGIL_OMEN, 'DB\n'),
            (_CGIL_LEGION, '26\n'),
            (emit_cgil('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        [
            (
                'sigil Disk { stance Idle; stance Fault; }\n'
                'spell take(sigil* Disk:Idle d) -> abyss { yield; }\n'
                'spell main() -> mark16 { sigil* Disk:Idle d; d = Disk:Fault; take(d); yield 0; }\n'
            ),
            (
                'sigil Disk { stance Idle; }\n'
                'spell mv(own sigil* Disk:Idle d) -> sigil* Disk { yield d; }\n'
                'spell main() -> mark16 { sigil* Disk:Idle d; d = Disk:Idle; mv(own &d); d = Disk:Idle; yield 0; }\n'
            ),
            'warden spell irq() -> abyss { flow x = 1.0; }\nspell main() -> mark16 { yield 0; }\n',
        ],
    ),
    'pine81009': (
        'pine',
        'Statically-typed language with fn/main, use io, alien C FFI, expression if/else, while, and io.println / CPython WASI',
        'https://github.com/Aavtic/pine',
        [
            (_PINE_FIB, '0\n1\n1\n2\n3\n5\n'),
            (_PINE_ALIEN, 'even+diff\n'),
            (_PINE_TYPES, 'prod=42\n'),
            (emit_pine('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        [
            'fn main() -> i32 { let x: i32 = "wrong"\n return 0 }\n',
            'fn helper() -> i32 { return 0 }\n',
            'fn main() -> i32 { io.println("missing use io")\n return 0 }\n',
        ],
    ),
    'cpe81009': (
        'CPE-Lang',
        'Line-oriented conversational language with set ... as int/string to ..., if/else/end, while/do/end, show / CPython WASI',
        'https://github.com/newton1306/CPE-Lang',
        [
            (_CPE_LOOP, '1\n2\n6\n24\n'),
            (_CPE_IF, 'big:\n10\n'),
            (_CPE_STR, 'Hello CPE\n1\n'),
            (emit_cpe('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'set missing to 10\n',
            'if 1 > 0 then\n    show 1\n',
            'set x as int to "not an int"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81009a.py', k], tests, ref)
