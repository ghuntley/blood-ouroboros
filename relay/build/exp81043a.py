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


def _escape_c_double(s, escape_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif escape_dollar and c == '$':
            out.append('\\$')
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


def _escape_ps_parens(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '(':
            out.append('\\(')
        elif c == ')':
            out.append('\\)')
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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_lazurite(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'lazurite81043')


def emit_ham(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ham println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'ham81043')


def emit_udfore(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('udfore println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'take println from io;\nprintln("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'udfore81043')


def emit_miniyu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('mini-yu .println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'val main : {} ->> {}\nlet () => "' + _escape_c_double(left) + D + _escape_c_double(right) + '" .println\n'
    return _make_source(raw, prog, 'miniyu81043')


def emit_orilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('OriLang say wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'orilang81043')


def emit_salivo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'module main;\n'
        '><salivo.std.core::{out};\n'
        'pub func main() -> int {\n'
        '    out("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'salivo81043')


def emit_fyr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('fyr println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'export func main() int {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'fyr81043')


def emit_llmnvm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'LS X1, "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'PUT X1\n'
        'EXIT\n'
    )
    return _make_source(raw, prog, 'llmnvm81043')


def emit_psylla(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('psylla say wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(' + _escape_ps_parens(left) + D + _escape_ps_parens(right) + ') say\n'
    return _make_source(raw, prog, 'psylla81043')


def emit_rym(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rym println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left, escape_dollar=True) + D + _escape_c_double(right, escape_dollar=True) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'rym81043')


SPECS = {
    'lazurite81043': (
        'lazurite',
        'Functional/imperative JVM language (func, match case binding, for/range/Array, print/println) / CPython WASI',
        'https://github.com/k1ngmang/lazurite',
        emit_lazurite,
        [
            (
                'func test(x) = match(x) {\n'
                '    case a: "case a: " + a\n'
                '    case b: "case b: " + b\n'
                '    case c: "case c: " + c\n'
                '}\n'
                'a = 10\n'
                'b = 20\n'
                'println test(15)\n'
                'println test(20)\n'
                'println test("test")\n',
                'case c: 15\ncase b: 20\ncase c: test\n',
            ),
            (
                'using "lzr.utils.streamApi"\n'
                'inputArray = range(0, 5)\n'
                'len = length(inputArray)\n'
                'result = Array(len)\n'
                'for(i = 0, i < len, i++) {\n'
                '    result[i] = 7\n'
                '}\n'
                'println(result)\n',
                '[7, 7, 7, 7, 7]\n',
            ),
            (
                'func fib(n) {\n'
                '    if (n < 2) { return n }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'print("fib=" + fib(8))\n',
                'fib=21',
            ),
        ],
        [
            'print("unterminated)\n',
            'println(undefined_var + 1)\n',
        ],
    ),
    'ham81043': (
        'ham',
        'Rust-inspired general-purpose language (fn, let, if/else, while, mut_sum, format, println) / CPython WASI',
        'https://github.com/marc2332/ham',
        emit_ham,
        [
            (
                'fn calc(value) {\n'
                '    if value == 5 {\n'
                '        return 0\n'
                '    }\n'
                '    value.mut_sum(1)\n'
                '    println(format("Value is {}", value))\n'
                '    return calc(value)\n'
                '}\n'
                'let _ = calc(0)\n',
                'Value is 1\nValue is 2\nValue is 3\nValue is 4\nValue is 5\n',
            ),
            (
                'let n = 1\n'
                'let acc = 1\n'
                'while n <= 5 {\n'
                '    acc = acc * n\n'
                '    n.mut_sum(1)\n'
                '}\n'
                'println(format("fact(5)={}", acc))\n',
                'fact(5)=120\n',
            ),
            (
                'fn classify(x) {\n'
                '    if x > 10 {\n'
                '        return "high"\n'
                '    } else {\n'
                '        return "low"\n'
                '    }\n'
                '}\n'
                'println(format("{} / {}", classify(12), classify(3)))\n',
                'high / low\n',
            ),
        ],
        [
            'println(missing_var)\n',
            'fn f(a) { return a }\nprintln(f(1, 2))\n',
        ],
    ),
    'udfore81043': (
        'udfore',
        'Statically typed OOP language (take println from io, type/constructor/operator+/cast String, let :=) / CPython WASI',
        'https://github.com/sleepy-monax/udfore',
        emit_udfore,
        [
            (
                'take println from io;\n'
                'type Vector {\n'
                '    int x;\n'
                '    int y;\n'
                '    int z;\n'
                '    constructor (float x, float y, float z) {\n'
                '        .x = x;\n'
                '        .y = y;\n'
                '        .z = z;\n'
                '    }\n'
                '    operator + (Vector vector) -> Vector {\n'
                '        return Vector(x + vector.x, y + vector.y, z + vector.z);\n'
                '    }\n'
                '    cast String {\n'
                '        return `[{x}, {y}, {z}]`;\n'
                '    }\n'
                '}\n'
                'let v1 := Vector(1, 2, 3);\n'
                'let v2 := Vector(4, 5, 6);\n'
                'let v3 := v1 + v2;\n'
                'println(`{v1} + {v2} = {v3}`);\n',
                '[1, 2, 3] + [4, 5, 6] = [5, 7, 9]\n',
            ),
            (
                'take println from io;\n'
                'let i := 1;\n'
                'let sum := 0;\n'
                'while (i <= 6) {\n'
                '    sum = sum + i;\n'
                '    i = i + 1;\n'
                '}\n'
                'println(`tri={sum}`);\n',
                'tri=21\n',
            ),
            (
                'take println from io;\n'
                'type Pair {\n'
                '    int a;\n'
                '    int b;\n'
                '    constructor (int a, int b) {\n'
                '        .a = a;\n'
                '        .b = b;\n'
                '    }\n'
                '    operator * (Pair other) -> Pair {\n'
                '        return Pair(a * other.a, b * other.b);\n'
                '    }\n'
                '    cast String {\n'
                '        return `({a}, {b})`;\n'
                '    }\n'
                '}\n'
                'let p := Pair(3, 4) * Pair(5, 6);\n'
                'println(p);\n',
                '(15, 24)\n',
            ),
        ],
        [
            'println("missing take from io");\n',
            'take println from io;\nlet x := MissingType(1);\n',
        ],
    ),
    'miniyu81043': (
        'mini-yu',
        'Dependently typed functional language (data ADT, val pure -> vs effectful ->>, pattern let =>, overloaded ops) / CPython WASI',
        'https://github.com/andreaslyn/mini-yu',
        emit_miniyu,
        [
            (
                '## ADT Nat addition\n'
                'data Nat : Ty\n'
                'of 0 : Nat\n'
                'of succ : Nat -> Nat\n'
                'val plus : Nat & Nat -> Nat\n'
                'let m 0 => m\n'
                'let m (succ n) => succ (plus m n)\n'
                'val main : {} ->> {}\n'
                'let () => (plus (succ (succ 0)) (succ 0)) .println\n',
                '(succ (succ (succ 0)))\n',
            ),
            (
                'data Nat : Ty\n'
                'of 0 : Nat\n'
                'of (++#Nat) : Nat -> Nat\n'
                'data Bool : Ty\n'
                'of false : Bool\n'
                'of true : Bool\n'
                'val 1 : Nat\n'
                'let => ++ 0\n'
                'val 2 : Nat\n'
                'let => ++ 1\n'
                'val (+#Nat) : Nat & Nat -> Nat\n'
                'let m 0 => m\n'
                'let m (++ n) => ++ (m + n)\n'
                'val (.is-even?#Nat) : Nat -> Bool\n'
                'let 0 => true\n'
                'let (++ 0) => false\n'
                'let (++ ++ n) => n .is-even?\n'
                'val main : {} ->> {}\n'
                'let () => ((2 + 2) .is-even?) .println\n',
                'true\n',
            ),
            (
                'data Bool : Ty\n'
                'of false : Bool\n'
                'of true : Bool\n'
                'val (+#Bool) : Bool & ([] -> Bool) -> Bool\n'
                'let true b => true\n'
                'let false b => b []\n'
                'val (*#Bool) : Bool & (() -> Bool) -> Bool\n'
                'let false b => false\n'
                'let true b => b ()\n'
                'val main : {} ->> {}\n'
                'let () => ((false + true) * true) .println\n',
                'true\n',
            ),
        ],
        [
            'val customPrint : Str -> {}\nlet s => s .println\nval main : {} ->> {}\nlet () => customPrint "illegal pure effect"\n',
            'val helper : Str -> Str\nlet s => s\n',
        ],
    ),
    'orilang81043': (
        'OriLang',
        'Juxtaposition-call imperative/functional language (hold, fold, give, when/else, loop, arrays, say) / CPython WASI',
        'https://github.com/ThanhTrucSolutions/OriLang',
        emit_orilang,
        [
            (
                'fold fib n {\n'
                '    when n < 2 { give n }\n'
                '    give fib (n - 1) + fib (n - 2)\n'
                '}\n'
                'say (fib 10)\n',
                '55\n',
            ),
            (
                'hold xs = [10, 20, 30]\n'
                'xs[1] = 99\n'
                'push (xs, 40)\n'
                'hold i = 0\n'
                'loop i < len xs {\n'
                '    say ("xs[" + str i + "] = " + str xs[i])\n'
                '    i = i + 1\n'
                '}\n',
                'xs[0] = 10\nxs[1] = 99\nxs[2] = 30\nxs[3] = 40\n',
            ),
            (
                'hold s = "OriLang"\n'
                'when len s > 3 && char_at s 0 == "O" {\n'
                '    say (substr s 0 3 + ":" + str (ord "A") + ":" + chr 66)\n'
                '} else {\n'
                '    say "nope"\n'
                '}\n',
                'Ori:65:B\n',
            ),
        ],
        [
            'say (yes + 1)\n',
            'say missing_identifier\n',
        ],
    ),
    'salivo81043': (
        'Salivo',
        'Ownership-scoped native language (module, >< imports, struct/impl Drop, Result/?, Vec, $ interpolation, out/outln) / CPython WASI',
        'https://github.com/Serion89/Salivo',
        emit_salivo,
        [
            (
                'module main;\n'
                '><salivo.std.core::{Result, ok, err, outln};\n'
                '><salivo.std.collections::{Vec, vecNew, push, veclen, get};\n'
                'pub struct Item { name: string, price: int }\n'
                'func parsePrice(text: string) -> Result<int, string> {\n'
                '    if (len(text) == 0) { return err<int, string>("empty price"); }\n'
                '    return ok<int, string>(text:int);\n'
                '}\n'
                'func total(items: Vec<Item>) -> int {\n'
                '    let mut sum = 0;\n'
                '    for (let mut i = 0; i < veclen<Item>(items); i = i + 1) {\n'
                '        sum = sum + get<Item>(items, i).price;\n'
                '    }\n'
                '    return sum;\n'
                '}\n'
                'func run() -> Result<int, string> {\n'
                '    let mut cart = vecNew<Item>();\n'
                '    cart = push<Item>(cart, Item { name: "tea", price: parsePrice("12")? });\n'
                '    cart = push<Item>(cart, Item { name: "cake", price: parsePrice("30")? });\n'
                '    return ok<int, string>(total(cart));\n'
                '}\n'
                'pub func main() -> int {\n'
                '    let r = run();\n'
                '    if (r.is_ok) { outln($"Total: {r.value}"); } else { outln("error: " + r.error); }\n'
                '    return 0;\n'
                '}\n',
                'Total: 42\n',
            ),
            (
                'module shapes;\n'
                '><salivo.std.core::{outln, Drop};\n'
                'pub struct Connection { int id; }\n'
                'impl Drop for Connection {\n'
                '    func drop(self) {\n'
                '        outln($"closing connection {self.id}");\n'
                '    }\n'
                '}\n'
                'func serve() -> int {\n'
                '    let conn = Connection { id: 7 };\n'
                '    outln($"serving on connection {conn.id}");\n'
                '    return 0;\n'
                '}\n'
                'func main() -> int {\n'
                '    serve();\n'
                '    outln("done");\n'
                '    return 0;\n'
                '}\n',
                'serving on connection 7\nclosing connection 7\ndone\n',
            ),
            (
                'module hello;\n'
                '><salivo.std.core::{out};\n'
                'func main() -> int {\n'
                '    let name = "  salivo  ";\n'
                '    let stage = 3;\n'
                '    out($"Hello from {name:trim:upper}, stage {stage}!");\n'
                '    return 0;\n'
                '}\n',
                'Hello from SALIVO, stage 3!',
            ),
        ],
        [
            'module bad;\npub func main() -> int {\n    let x = 1;\n    x = 2;\n    return 0;\n}\n',
            'module bad2;\n><salivo.std.collections::{vecNew, get};\npub func main() -> int {\n    let v = vecNew<int>();\n    let y = get<int>(v, 5);\n    return 0;\n}\n',
        ],
    ),
    'fyr81043': (
        'fyr',
        'Systems and application language (export func main() int, typed func, var/let/:=, if/else, for, println) / CPython WASI',
        'https://github.com/vs-ude/fyr',
        emit_fyr,
        [
            (
                'func sumTo(n int) int {\n'
                '    acc := 0\n'
                '    for i := 1; i <= n; i++ {\n'
                '        acc = acc + i\n'
                '    }\n'
                '    return acc\n'
                '}\n'
                'export func main() int {\n'
                '    println("sum=" + str(sumTo(10)))\n'
                '    return 0\n'
                '}\n',
                'sum=55\n',
            ),
            (
                'func fact(n int) int {\n'
                '    if n <= 1 {\n'
                '        return 1\n'
                '    }\n'
                '    return n * fact(n - 1)\n'
                '}\n'
                'export func main() int {\n'
                '    var res int = fact(6)\n'
                '    println(res)\n'
                '    return 0\n'
                '}\n',
                '720\n',
            ),
            (
                'export func main() int {\n'
                '    let a = 3 * 4 + 5\n'
                '    if a > 10 {\n'
                '        print("ok:" + str(a))\n'
                '    } else {\n'
                '        print("no")\n'
                '    }\n'
                '    return 0\n'
                '}\n',
                'ok:17',
            ),
        ],
        [
            'func helper() int { return 1 }\n',
            'export func main() int {\n    println(missing_sym)\n    return 0\n}\n',
        ],
    ),
    'llmnvm81043': (
        'llm_native_virtual_machine',
        'Assembly language with X0..X32 general registers, C0..C32 FILO context stacks, branch/ALU/stack/IO ops / CPython WASI',
        'https://github.com/HuyNguyenAu/llm_native_virtual_machine',
        emit_llmnvm,
        [
            (
                'LI X1, 3\n'
                'LI X2, 0\n'
                'LS X4, "tick"\n'
                'LOOP:\n'
                'BEQ X1, X2, DONE\n'
                'PLN X4\n'
                'SUBI X1, 1\n'
                'BEQ X0, X0, LOOP\n'
                'DONE:\n'
                'LS X5, "done"\n'
                'PLN X5\n'
                'EXIT\n',
                'tick\ntick\ntick\ndone\n',
            ),
            (
                'LS X1, "first"\n'
                'LS X2, "second"\n'
                'PSH C1, X1, "user"\n'
                'PSH C1, X2, "assistant"\n'
                'MVC C2, C1\n'
                'POP X3, C2\n'
                'PUT X3\n'
                'LS X6, "|"\n'
                'PUT X6\n'
                'POP X4, C2\n'
                'PLN X4\n'
                'EXIT\n',
                'second|first\n',
            ),
            (
                'LI X1, 14\n'
                'LI X2, 29\n'
                'BLT X1, X2, SECOND\n'
                'PLN X1\n'
                'EXIT\n'
                'SECOND:\n'
                'MV X3, X2\n'
                'SUBI X3, 4\n'
                'PLN X3\n'
                'EXIT\n',
                '25\n',
            ),
        ],
        [
            'LI X99, 1\nEXIT\n',
            'POP X1, C0\nEXIT\n',
        ],
    ),
    'psylla81043': (
        'psylla',
        'PostScript-like concatenative RPN stack language (/name, {...} procs, def/bind, roll, ifelse, for, range, reduce, say) / CPython WASI',
        'https://github.com/urbic/psylla',
        emit_psylla,
        [
            (
                '/factorial\n'
                '{\n'
                '    dup iszero\n'
                '    { pop 1 }\n'
                '    { dup 1 sub factorial mul }\n'
                '    ifelse\n'
                '}\n'
                'bind def\n'
                '5 factorial tostring say\n',
                '120\n',
            ),
            (
                '/factorial\n'
                '{\n'
                '    1 2 1 4 -1 roll { mul } for\n'
                '}\n'
                'bind def\n'
                '6 factorial tostring say\n',
                '720\n',
            ),
            (
                '/factorial\n'
                '{\n'
                '    1 1 3 -1 roll range 1 { mul } reduce\n'
                '}\n'
                'bind def\n'
                '7 factorial tostring say\n',
                '5040\n',
            ),
        ],
        [
            'pop\n',
            '5 nonexistent_word\n',
        ],
    ),
    'rym81043': (
        'rym',
        'Rust/Swift-inspired typed language (fn, let/const shadowing, closures, UFCS chains, for .. in ..=.., ++, $, match, println) / CPython WASI',
        'https://github.com/nikabyn/rym',
        emit_rym,
        [
            (
                'fn game(x: UInt) -> String {\n'
                '    let rule = { acc, num, word ->\n'
                '        if ((x % num) == 0) acc ++ word else acc\n'
                '    };\n'
                '    let default_rule = { acc ->\n'
                '        if (acc != "") acc else x.to_string()\n'
                '    };\n'
                '    String.new()\n'
                '      .rule(3, "Fizz")\n'
                '      .rule(5, "Buzz")\n'
                '      .rule(7, "Splash")\n'
                '      .default_rule()\n'
                '}\n'
                'fn main() {\n'
                '    println(game(15) ++ "," ++ game(21) ++ "," ++ game(11));\n'
                '}\n',
                'FizzBuzz,FizzSplash,11\n',
            ),
            (
                'fn main() {\n'
                '    let msg = "Hello World";\n'
                '    let num = 2 * (10 - 1);\n'
                '    const msg = msg + "!";\n'
                '    println("Combined: $msg $num");\n'
                '}\n',
                'Combined: Hello World! 18\n',
            ),
            (
                'fn check(v: Int) -> Result {\n'
                '    if (v > 0) Ok(v * 2) else Err("bad")\n'
                '}\n'
                'fn sum_checks(n: Int) -> Int {\n'
                '    if (n <= 0) {\n'
                '        return 0;\n'
                '    }\n'
                '    let r = match check(n) {\n'
                '        Ok(val) => val,\n'
                '        err => 0,\n'
                '    };\n'
                '    r + sum_checks(n - 1)\n'
                '}\n'
                'fn main() {\n'
                '    let acc = 0;\n'
                '    for i in 1..=3 {\n'
                '        print(i);\n'
                '    }\n'
                '    println(":" ++ sum_checks(3).to_string());\n'
                '}\n',
                '123:12\n',
            ),
        ],
        [
            'fn main() {\n    println(missing_var);\n}\n',
            'fn helper() -> Int { 1 }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: fn for k, (_, _, _, fn, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81043a.py', k], tests, ref)
