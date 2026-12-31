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


def _escape_c_double(s, esc_dollar=False, esc_lbrace=False):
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
        elif esc_dollar and ch == '$':
            out.append('\\$')
        elif esc_lbrace and ch == '{':
            out.append('\\{')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(ch)
    return ''.join(out)


def emit_amrees(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('amrees wrapper requires trailing LF')
    parts = [f'say "{_escape_c_double(line)}"\n' for line in raw[:-1].split('\n')]
    return _make_source(raw, ''.join(parts), 'amrees82030')


def emit_lucis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    code = (
        'use std::log::print;\n'
        'fn main() int32 {\n'
        f'    print("{_escape_c_double(raw)}");\n'
        '    ret 0;\n'
        '}\n'
    )
    return _make_source(raw, code, 'lucis82030')


def emit_nuni(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('nuni wrapper requires trailing LF')
    lines = [f'        Console.print "{_escape_c_double(line)}"\n' for line in raw[:-1].split('\n')]
    code = 'module Main exposing (main)\n\nmain =\n    do\n' + ''.join(lines)
    return _make_source(raw, code, 'nuni82030')


def emit_zisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    return _make_source(raw, f'(print "{_escape_c_double(raw)}")\n', 'zisp82030')


def emit_acai(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('acai-language wrapper requires trailing LF')
    parts = [f'show "{_escape_c_double(line, esc_lbrace=True)}"\n' for line in raw[:-1].split('\n')]
    return _make_source(raw, ''.join(parts), 'acai82030')


def emit_vora(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Vora wrapper requires trailing LF')
    parts = [f'print("{_escape_c_double(line, esc_dollar=True)}")\n' for line in raw[:-1].split('\n')]
    return _make_source(raw, ''.join(parts), 'vora82030')


def emit_helio(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('helio wrapper requires trailing LF')
    lines = [f'    io.println("{_escape_c_double(line, esc_dollar=True)}");\n' for line in raw[:-1].split('\n')]
    code = 'import io;\n\nfunc main() {\n' + ''.join(lines) + '}\n'
    return _make_source(raw, code, 'helio82030')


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
    'amrees82030': emit_amrees,
    'lucis82030': emit_lucis,
    'nuni82030': emit_nuni,
    'zisp82030': emit_zisp,
    'acai82030': emit_acai,
    'vora82030': emit_vora,
    'helio82030': emit_helio,
}

# --- Positive & negative test suites ---

_AMREES_OOP = (
    "interface Shape {\n"
    "    fn area() -> float;\n"
    "}\n"
    "class Circle implements Shape {\n"
    "    radius: float;\n"
    "    fn new(r: float) -> Circle {\n"
    "        return Circle { radius: r };\n"
    "    }\n"
    "    fn area() -> float {\n"
    "        return 3 * self.radius * self.radius;\n"
    "    }\n"
    "}\n"
    "fn main() {\n"
    "    let c = Circle::new(5);\n"
    "    print(\"Circle area: \" + c.area().to_string());\n"
    "}\n"
)

_AMREES_LIST = (
    "import std::collections::List;\n"
    "fn main() {\n"
    "    let items = List::new();\n"
    "    items.push(\"AMREES\");\n"
    "    items.push(\"Compiler\");\n"
    "    items.push(\"LLVM\");\n"
    "    print(\"Count: \" + items.len().to_string());\n"
    "}\n"
)

_AMREES_LOOP = (
    "set acc: int = 1\n"
    "set i: int = 1\n"
    "while i <= 5 {\n"
    "    acc = acc * i\n"
    "    i = i + 1\n"
    "}\n"
    "say \"5!=\" + acc.to_string()\n"
)

_LUCIS_GENERICS = (
    "use std::log::println;\n"
    "struct Node<T> {\n"
    "    T value;\n"
    "}\n"
    "extend Node<T> {\n"
    "    fn create(T val) Node<T> {\n"
    "        ret Node<T> { value: val };\n"
    "    }\n"
    "    fn getValue(&self) T {\n"
    "        ret self.value;\n"
    "    }\n"
    "}\n"
    "fn max<T>(T a, T b) T {\n"
    "    ret a > b ? a : b;\n"
    "}\n"
    "fn main() int32 {\n"
    "    Node<int32> n = Node::create(42);\n"
    "    int32 val = n.getValue();\n"
    "    int32 m = max(3, 7);\n"
    "    println(val);\n"
    "    println(m);\n"
    "    ret 0;\n"
    "}\n"
)

_LUCIS_COMP = (
    "use std::log::println;\n"
    "fn main() int32 {\n"
    "    int32 sum = 0;\n"
    "    for int32 x in [n * 2 | for int32 n in 1..=5 if n % 2 == 1] {\n"
    "        sum = sum + x;\n"
    "    }\n"
    "    println(sum);\n"
    "    ret 0;\n"
    "}\n"
)

_LUCIS_FOR = (
    "use std::log::print;\n"
    "fn main() int32 {\n"
    "    int32 acc = 1;\n"
    "    for (int32 i = 2; i <= 6; i = i + 1) {\n"
    "        if i == 4 { continue; }\n"
    "        acc = acc * i;\n"
    "    }\n"
    "    print(\"p=\");\n"
    "    print(acc);\n"
    "    ret 0;\n"
    "}\n"
)

_NUNI_PIPELINE = (
    "module Main exposing (main)\n"
    "\n"
    "main =\n"
    "    do\n"
    "        errors <-\n"
    "            [ \"200 ok\", \"500 err\", \"404 miss\", \"500 fail\" ]\n"
    "                |> List.filter (String.contains \"500\")\n"
    "                |> List.foldl (\\_ count -> count + 1) 0\n"
    "                |> Task.succeed\n"
    "        Console.print (String.fromInt errors ++ \" errors\")\n"
)

_NUNI_CASE = (
    "module Main exposing (main)\n"
    "\n"
    "type alias Order =\n"
    "    { item : String, count : Int }\n"
    "\n"
    "confirm order =\n"
    "    { order | count = max 1 order.count }\n"
    "\n"
    "describe req =\n"
    "    case ( req.method, req.path ) of\n"
    "        ( \"GET\", [ \"hello\", name ] ) ->\n"
    "            \"Hello, \" ++ name ++ \"!\"\n"
    "\n"
    "        _ ->\n"
    "            \"404\"\n"
    "\n"
    "main =\n"
    "    do\n"
    "        let o = confirm { item = \"tea\", count = 0 }\n"
    "        Console.print (describe { method = \"GET\", path = [ \"hello\", \"Nuni\" ] } ++ \":\" ++ String.fromInt o.count)\n"
)

_NUNI_REC = (
    "module Main exposing (main)\n"
    "\n"
    "fact n =\n"
    "    if n <= 1 then 1 else n * fact (n - 1)\n"
    "\n"
    "main =\n"
    "    Console.print (String.fromInt (fact 6))\n"
)

_ZISP_OOP = (
    "(var \"epicTable\" (createTable))\n"
    "(put epicTable \"counter\" 0)\n"
    "(def count (self) (\n"
    "    (var \"counter\" (kget self \"counter\"))\n"
    "    (print \"Count: \")\n"
    "    (println counter)\n"
    "    (put self \"counter\" (+ counter 1))\n"
    "))\n"
    "(put epicTable \"count\" count)\n"
    "(runMethod epicTable \"count\" [])\n"
    "(runMethod epicTable \"count\" [])\n"
)

_ZISP_REC = (
    "(def fib (n) (\n"
    "    if (or (eq n 0) (eq n 1))\n"
    "        n\n"
    "        (+ (fib (- n 1)) (fib (- n 2)))\n"
    "))\n"
    "(println (fib 8))\n"
)

_ZISP_LIST = (
    "(var \"xs\" [10 20])\n"
    "(append xs 30)\n"
    "(insert xs 1 15)\n"
    "(var \"last\" (pop xs))\n"
    "(println (+ (iget xs 1) last))\n"
)

_ACAI_IF = (
    "set name to \"Acai\"\n"
    "set count = 3\n"
    "show \"Hello {name}!\"\n"
    "if count >= 3 then\n"
    "    show \"Ready\"\n"
    "else\n"
    "    show \"Not ready\"\n"
    "end\n"
)

_ACAI_LOOPS = (
    "set total to 0\n"
    "for i from 1 to 5\n"
    "    set total = total + i\n"
    "end\n"
    "set k to 1\n"
    "repeat while k <= 3\n"
    "    set total = total + k\n"
    "    set k = k + 1\n"
    "end\n"
    "show total\n"
)

_ACAI_UNTIL = (
    "set n = 10\n"
    "repeat until n <= 4\n"
    "    set n = n - 2\n"
    "end\n"
    "show \"n={n}\"\n"
)

_VORA_MATCH_CLOSURE = (
    "func makeCounter() {\n"
    "    let count = 0\n"
    "    return func() { count = count + 1; return count }\n"
    "}\n"
    "let c = makeCounter()\n"
    "let a = c()\n"
    "let b = c()\n"
    "let grade = match 85 {\n"
    "    90..=100 => \"A\",\n"
    "    80..=89 => \"B\",\n"
    "    _ => \"C\"\n"
    "}\n"
    "print(\"${a}:${b}:${grade}\")\n"
)

_VORA_CLASS_TRY = (
    "class Animal(name) {\n"
    "    this.name = name\n"
    "    func speak() { return \"...\" }\n"
    "}\n"
    "class Puppy : Animal (name) {\n"
    "    func speak() { return super.speak() + \"woof:\" + this.name }\n"
    "}\n"
    "let p = Puppy(\"Max\")\n"
    "try {\n"
    "    throw p.speak()\n"
    "} catch (e) {\n"
    "    print(\"caught=\" + e)\n"
    "} finally {\n"
    "    print(\"done\")\n"
    "}\n"
)

_VORA_COLL = (
    "let s = Set([1, 2, 2, 3])\n"
    "s.add(4)\n"
    "let m = Map()\n"
    "m.set(\"k\", 10)\n"
    "m[\"y\"] = 20\n"
    "let [head, ...rest] = [7, 8, 9]\n"
    "print(s.size, m[\"k\"] + m.get(\"y\"), head, len(rest))\n"
)

_HELIO_NAMED = (
    "import io;\n"
    "func greet(name: string = \"world\") -> string {\n"
    "    \"Hello, $name!\";\n"
    "}\n"
    "func main() {\n"
    "    io.println(greet());\n"
    "    io.println(greet(name: \"Helio\"));\n"
    "}\n"
)

_HELIO_ARENA = (
    "import array;\n"
    "import io;\n"
    "func fill(memory: arena) -> owned[int] in memory {\n"
    "    array.alloc(memory, 3, 14);\n"
    "}\n"
    "func main() {\n"
    "    arena scratch {\n"
    "        val values = fill(scratch);\n"
    "        val window = array.slice(values, 0, 2);\n"
    "        io.println(window[0] + window[1]);\n"
    "    }\n"
    "}\n"
)

_HELIO_IF = (
    "import io;\n"
    "func fib(n: int) -> int {\n"
    "    if n <= 1 { n; } else { fib(n - 1) + fib(n - 2); }\n"
    "}\n"
    "func main() {\n"
    "    var acc = 0;\n"
    "    for i in 1..=5 {\n"
    "        acc = acc + fib(i);\n"
    "    }\n"
    "    io.println(\"sum=${acc}\");\n"
    "}\n"
)

SPECS = {
    'amrees82030': (
        'amrees',
        'Statically typed language with ARC, OOP, generics, set/let/fn/say / CPython WASI',
        'https://github.com/abujabarmubarak/amrees',
        [
            (_AMREES_OOP, 'Circle area: 75\n'),
            (_AMREES_LIST, 'Count: 3\n'),
            (_AMREES_LOOP, '5!=120\n'),
            (emit_amrees('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'say unknown_var\n',
            'fn main() { let x = 1 / 0; }\n',
            'say "unterminated\n',
        ],
    ),
    'lucis82030': (
        'Lucis',
        'Compiled LLVM-targeted systems language with struct/extend/generics/fn / CPython WASI',
        'https://github.com/CarlosDlw/Lucis',
        [
            (_LUCIS_GENERICS, '42\n7\n'),
            (_LUCIS_COMP, '18\n'),
            (_LUCIS_FOR, 'p=180'),
            (emit_lucis('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fn helper() int32 { ret 1; }\n',
            'fn main() int32 { println("no import"); ret 0; }\n',
            'use std::log::println;\nfn main() int32 { int32 x = 5 / 0; ret 0; }\n',
        ],
    ),
    'nuni82030': (
        'nuni',
        'Functional Elm-syntax language with Perceus RC, do/case/pipes/Console.print / CPython WASI',
        'https://github.com/nuni-lang/nuni',
        [
            (_NUNI_PIPELINE, '2 errors\n'),
            (_NUNI_CASE, 'Hello, Nuni!:1\n'),
            (_NUNI_REC, '720\n'),
            (emit_nuni('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'module Main exposing (main)\nx = 1\n',
            'module Main exposing (main)\nmain = Console.print (String.fromInt (1 // 0))\n',
            'module Main exposing (main)\nmain = Console.print missingVar\n',
        ],
    ),
    'zisp82030': (
        'zisp',
        'Zig-implemented Lisp with contexts, def, var/global, tables, lists, print / CPython WASI',
        'https://github.com/HyperCodec/zisp',
        [
            (_ZISP_OOP, 'Count: 0\nCount: 1\n'),
            (_ZISP_REC, '21\n'),
            (_ZISP_LIST, '45\n'),
            (emit_zisp('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '(println missing_sym)\n',
            '(println (/ 10 0))\n',
            '(println "unclosed\n',
        ],
    ),
    'acai82030': (
        'acai-language',
        'Hybrid conversational/symbolic language with set/show/if/repeat/for / CPython WASI',
        'https://github.com/acai-lang/acai-language',
        [
            (_ACAI_IF, 'Hello Acai!\nReady\n'),
            (_ACAI_LOOPS, '21\n'),
            (_ACAI_UNTIL, 'n=4\n'),
            (emit_acai('a"b\\c{}\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c{}\nd\nZ\n'),
        ],
        [
            'show missing_var\n',
            'if 1 == 1 then\nshow "no end"\n',
            'set x = 10 / 0\n',
        ],
    ),
    'vora82030': (
        'Vora',
        'Dynamically typed scripting language with let/const/func/class/match/try / CPython WASI',
        'https://github.com/Vora-lang/Vora',
        [
            (_VORA_MATCH_CLOSURE, '1:2:B\n'),
            (_VORA_CLASS_TRY, 'caught=...woof:Max\ndone\n'),
            (_VORA_COLL, '4 30 7 2\n'),
            (emit_vora('a"b\\c$d\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c$d\nZ\n'),
        ],
        [
            'const y = 42\ny = 10\n',
            'throw "uncaught error"\n',
            'print(1 / 0)\n',
        ],
    ),
    'helio82030': (
        'helio',
        'No-GC statically typed language with import io/val/var/func/arena/io.println / CPython WASI',
        'https://github.com/helio-lang/helio',
        [
            (_HELIO_NAMED, 'Hello, world!\nHello, Helio!\n'),
            (_HELIO_ARENA, '28\n'),
            (_HELIO_IF, 'sum=12\n'),
            (emit_helio('a"b\\c$d\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c$d\nZ\n'),
        ],
        [
            'import io;\nfunc main() { val x = 1; x = 2; }\n',
            'func main() { io.println("no import"); }\n',
            'import io;\nfunc helper() -> int { 1; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82030a.py', k], tests, ref)
