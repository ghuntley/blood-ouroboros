"""Module contract for exp810 lane 53: seal, wala, Yolish, kriol, medaka, neyuki, ObSL, vyto."""
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ exactly once'
    assert text.count(D) == 1, 'wrapped source must contain __INSERT_TABLE__ exactly once'
    assert text.isascii(), 'wrapped source must be pure ASCII'
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_c(s):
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


def _esc_wat(s):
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
            out.append(f'\\{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_seal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Seal wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    return _make_source(raw, f'print("{_esc_c(left)}{D}{_esc_c(right)}")\n', 'seal81053')


def emit_wala(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if '\x00' not in raw:
        body = (
            'module\n'
            '  import "wasi_snapshot_preview1" "fd_write"\n'
            '    func $fd_write\n'
            '      param i32 i32 i32 i32\n'
            '      result i32\n'
            '  memory 128\n'
            f'  data (i32.const 16) "{_esc_wat(left)}{D}{_esc_wat(right)}\\00"\n'
            '  func $_start export()\n'
            '    i32 $p\n'
            '    {$p = 16}\n'
            '    block $done\n'
            '      loop $scan\n'
            '        br_if $done (i32.eqz (i32.load8_u $p))\n'
            '        {$p = {$p + 1}}\n'
            '        br $scan\n'
            '    i32.store 0 16\n'
            '    i32.store 4 {$p - 16}\n'
            '    drop ($fd_write 1 0 1 8)\n'
        )
    else:
        off_d = 16 + len(left)
        off_r = 0x500000
        body = (
            'module\n'
            '  import "wasi_snapshot_preview1" "fd_write"\n'
            '    func $fd_write\n'
            '      param i32 i32 i32 i32\n'
            '      result i32\n'
            '  memory 128\n'
            f'  data (i32.const 16) "{_esc_wat(left)}"\n'
            f'  data (i32.const {off_d}) "{D}\\00"\n'
            f'  data (i32.const {off_r}) "{_esc_wat(right)}"\n'
            '  func $_start export()\n'
            '    i32 $p\n'
            f'    {{$p = {off_d}}}\n'
            '    block $done\n'
            '      loop $scan\n'
            '        br_if $done (i32.eqz (i32.load8_u $p))\n'
            '        {$p = {$p + 1}}\n'
            '        br $scan\n'
            '    i32.store 0 16\n'
            f'    i32.store 4 {len(left)}\n'
            '    drop ($fd_write 1 0 1 8)\n'
            f'    i32.store 0 {off_d}\n'
            f'    i32.store 4 {{$p - {off_d}}}\n'
            '    drop ($fd_write 1 0 1 8)\n'
            f'    i32.store 0 {off_r}\n'
            f'    i32.store 4 {len(right)}\n'
            '    drop ($fd_write 1 0 1 8)\n'
        )
    return _make_source(raw, body, 'wala81053')


def emit_yolish(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Yolish wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'fn main() {{\n    y.println("{_esc_c(left)}{D}{_esc_c(right)}")\n}}\n'
    return _make_source(raw, code, 'yolish81053')


def emit_kriol(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'fn inisiu() {{\n    mostra("{_esc_c(left)}{D}{_esc_c(right)}");\n}}\n'
    return _make_source(raw, code, 'kriol81053')


def emit_medaka(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Medaka wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'main = println "{_esc_c(left)}{D}{_esc_c(right)}"\n'
    return _make_source(raw, code, 'medaka81053')


def emit_neyuki(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Neyuki wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'print("{_esc_c(left)}{D}{_esc_c(right)}")\n'
    return _make_source(raw, code, 'neyuki81053')


def emit_obsl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'print "{_esc_c(left)}{D}{_esc_c(right)}";\n'
    return _make_source(raw, code, 'obsl81053')


def emit_vyto(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Vyto wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'fn main() {{\n    print("{_esc_c(left)}{D}{_esc_c(right)}");\n}}\n'
    return _make_source(raw, code, 'vyto81053')


wrap = {
    'seal81053': emit_seal,
    'wala81053': emit_wala,
    'yolish81053': emit_yolish,
    'kriol81053': emit_kriol,
    'medaka81053': emit_medaka,
    'neyuki81053': emit_neyuki,
    'obsl81053': emit_obsl,
    'vyto81053': emit_vyto,
}


def _slot(t):
    m = '@@EXP81053_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mk = _slot(t)
    body = json.dumps(t.replace(D, mk))
    res = f'const d={json.dumps(D)};std.out.puts({body}.split({json.dumps(mk)}).join(d));\n'
    assert res.count(D) == 1 and res.isascii()
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mk = _slot(t)
    body = json.dumps(t.replace(D, mk))
    res = f'd={json.dumps(D)}\nprint({body}.replace({json.dumps(mk)},d),end="")\n'
    assert res.count(D) == 1 and res.isascii()
    return res


SPECS = {
    'seal81053': (
        'seal',
        'Indentation-based embeddable scripting language with tables, define functions, -> method dispatch, and String extensions / CPython WASI',
        'python',
        ['-B', '/tools/exp81053a.py', 'seal81053'],
        'https://github.com/huseynaghayev/seal',
        [
            # 1. Exact README example: tables, define, -> method, String.underscore
            (
                'person = {\n'
                '    name = "John",\n'
                '    age = 30,\n'
                '}\n'
                'define greet(name)\n'
                '    print("Hello,", name)\n'
                'greet(person.name)\n'
                'person.talk = define(self)\n'
                '    print("My name is", self.name, "and I am", self.age)\n'
                'person->talk()\n'
                'String.underscore = define(self)\n'
                '    return "__" + self->upper() + "__"\n'
                'print("seal"->underscore())\n',
                'Hello, John\nMy name is John and I am 30\n__SEAL__\n',
            ),
            # 2. Recursive factorial + while loop + if/elif/else
            (
                'define fact(n)\n'
                '    if n <= 1\n'
                '        return 1\n'
                '    return n * fact(n - 1)\n'
                'i = 1\n'
                'sum = 0\n'
                'while i <= 4\n'
                '    sum += fact(i)\n'
                '    i += 1\n'
                'print(sum, fact(5))\n',
                '33 120\n',
            ),
            # 3. Closures & higher-order dispatch
            (
                'define make_adder(k)\n'
                '    return define(x)\n'
                '        return x + k\n'
                'add10 = make_adder(10)\n'
                'print(add10(32))\n',
                '42\n',
            ),
            (
                emit_seal('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'print("unterminated\n',
            'print(undefined_var)\n',
            'define f(x)\nprint(1)\n',
        ],
    ),
    'wala81053': (
        'wala',
        'Human-friendly WebAssembly Text (WAT) language with sweet expressions, curly infix, neoteric calls, short constants, and WASI fd_write / QuickJS',
        'qjs',
        ['--std', '--script', '/tools/exp81053_wala.js'],
        'https://github.com/CalmSystem/wala',
        [
            # 1. Exact README fib with sweet expressions, curly infix, neoteric $fib{...}, short consts, WASI fd_write
            (
                'module\n'
                '  import "wasi_snapshot_preview1" "fd_write"\n'
                '    func $fd_write\n'
                '      param i32 i32 i32 i32\n'
                '      result i32\n'
                '  memory 2\n'
                '  func $fib export()\n'
                '    u64 $n -> ?\n'
                '    if {$n <= 2}\n'
                '      1\n'
                '      +\n'
                '        $fib{$n - 2}\n'
                '        $fib{$n - 1}\n'
                '  func $write_u64\n'
                '    param $v i64\n'
                '    i32 $pos\n'
                '    {$pos = 160}\n'
                '    block $done\n'
                '      loop $digits\n'
                '        br_if $done (i64.eqz $v)\n'
                '        {$pos = {$pos - 1}}\n'
                '        i32.store8 $pos (i32.add 48 (i32.wrap_i64 (i64.rem_u $v 10i64)))\n'
                '        {$v = (i64.div_u $v 10i64)}\n'
                '        br $digits\n'
                '    i32.store 0 $pos\n'
                '    i32.store 4 {160 - $pos}\n'
                '    drop ($fd_write 1 0 1 8)\n'
                '  func $_start export()\n'
                '    $write_u64 ($fib 10u64)\n',
                '55',
            ),
            # 2. Define constants :=, globals, operand deduction, multi-op curly infix {a + b + c}
            (
                'module\n'
                '  import "wasi_snapshot_preview1" "fd_write"\n'
                '    func $fd_write\n'
                '      param i32 i32 i32 i32\n'
                '      result i32\n'
                '  memory 1\n'
                '  func $_start export()\n'
                '    i32 $res\n'
                '    {$C := 5}\n'
                '    {$res = {65 + $C + 2}}\n'
                '    i32.store8 16 $res\n'
                '    i32.store8 17 10\n'
                '    i32.store 0 16\n'
                '    i32.store 4 2\n'
                '    drop ($fd_write 1 0 1 8)\n',
                'H\n',
            ),
            # 3. Standard parenthesized WAT compatibility + data segment
            (
                '(module\n'
                '  (import "wasi_snapshot_preview1" "fd_write" (func $fd_write (param i32 i32 i32 i32) (result i32)))\n'
                '  (memory 1)\n'
                '  (data (i32.const 32) "WAT_OK\\n")\n'
                '  (func $_start (export "_start")\n'
                '    (i32.store (i32.const 0) (i32.const 32))\n'
                '    (i32.store (i32.const 4) (i32.const 7))\n'
                '    (drop (call $fd_write (i32.const 1) (i32.const 0) (i32.const 1) (i32.const 8)))))\n',
                'WAT_OK\n',
            ),
            (
                emit_wala('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'module\n  func $_start export()\n    unknown_op 1\n',
            '(module (memory 1) (func $_start (export "_start") (drop (i32.div_s (i32.const 1) (i32.const 0)))))\n',
            'module\n  func $a\n    i32.const 1\n',
        ],
    ),
    'yolish81053': (
        'Yolish',
        'Lightweight C-implemented language with -- comments, fn definitions, if/else, arrays, closures, and y.println() / CPython WASI',
        'python',
        ['-B', '/tools/exp81053a.py', 'yolish81053'],
        'https://github.com/rahadbhuiya/Yolish',
        [
            # 1. Exact README fib(10)
            (
                '-- hello.y\n'
                'fn fib(n) {\n'
                '    if n <= 1 { return n }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'fn main() {\n'
                '    y.println(fib(10))\n'
                '}\n',
                '55\n',
            ),
            # 2. Loops, arrays, break/continue, arithmetic
            (
                'fn main() {\n'
                '    let xs = [1, 2, 3, 4, 5]\n'
                '    let sum = 0\n'
                '    for x in xs {\n'
                '        if x == 3 { continue }\n'
                '        sum += x * 2\n'
                '    }\n'
                '    y.println("sum=" + str(sum))\n'
                '}\n',
                'sum=24\n',
            ),
            # 3. Closures & while loop
            (
                'fn make_mul(k) {\n'
                '    return fn(x) { return x * k }\n'
                '}\n'
                'fn main() {\n'
                '    let triple = make_mul(3)\n'
                '    let i = 1\n'
                '    let acc = 1\n'
                '    while i <= 3 {\n'
                '        acc = triple(acc)\n'
                '        i += 1\n'
                '    }\n'
                '    y.println(acc)\n'
                '}\n',
                '27\n',
            ),
            (
                emit_yolish('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn main() { y.println(1) \n',
            'fn main() { y.println(not_defined) }\n',
            'fn f(a, b) { return a + b }\nfn main() { y.println(f(1)) }\n',
        ],
    ),
    'kriol81053': (
        'kriol',
        'Cape Verdean Creole programming language with fn inisiu(), si/sinon, sin/nau, f-strings, and mostra/mostraln / CPython WASI',
        'python',
        ['-B', '/tools/exp81053a.py', 'kriol81053'],
        'https://github.com/kriol-lang/kriol',
        [
            # 1. Exact README ola / inisiu example
            (
                'fn ola(textu nomi, bool na_kriolu) {\n'
                '    si na_kriolu {\n'
                '        mostraln(f"Ola {nomi}, ami nta programa na Kriol!");\n'
                '    } sinon {\n'
                '        mostraln(f"Hello {nomi}, I program in Kriol!");\n'
                '    }\n'
                '}\n'
                'fn inisiu() {\n'
                '    textu nomi = "Ada";\n'
                '    ola(nomi, sin);\n'
                '    ola(nomi, nau);\n'
                '}\n',
                'Ola Ada, ami nta programa na Kriol!\nHello Ada, I program in Kriol!\n',
            ),
            # 2. Recursive fibonacci + retorna + typed params
            (
                'fn fib(int n) -> int {\n'
                '    si n <= 1 {\n'
                '        retorna n;\n'
                '    }\n'
                '    retorna fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'fn inisiu() {\n'
                '    mostraln(fib(9));\n'
                '}\n',
                '34\n',
            ),
            # 3. While loop (amentras) + mostra (no newline)
            (
                'fn inisiu() {\n'
                '    int i = 0;\n'
                '    amentras i < 4 {\n'
                '        mostra(i);\n'
                '        i += 1;\n'
                '    }\n'
                '    mostraln("!");\n'
                '}\n',
                '0123!\n',
            ),
            (
                emit_kriol('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn inisiu( { mostraln("x"); }\n',
            'fn inisiu() { ka_ezisti(); }\n',
            'fn outro() { mostraln("no entry"); }\n',
        ],
    ),
    'medaka81053': (
        'medaka',
        'Practical functional language with data ADTs, pattern matching, type signatures, let blocks, \\{expr} interpolation, and println / CPython WASI',
        'python',
        ['-B', '/tools/exp81053a.py', 'medaka81053'],
        'https://github.com/MedakaLang/medaka',
        [
            # 1. Exact README Shape ADT + pattern matching + map + string interpolation
            (
                'data Shape\n'
                '  = Circle Float\n'
                '  | Rect Float Float\n\n'
                'area : Shape -> Float\n'
                'area (Circle r) = 3.14159 * r * r\n'
                'area (Rect w h) = w * h\n\n'
                'main =\n'
                '  let shapes = [Circle 1.0, Rect 3.0 4.0]\n'
                '  println "areas: \\{map area shapes}"\n',
                'areas: [3.14159, 12.0]\n',
            ),
            # 2. Recursive pattern matching on ints + lists
            (
                'fact : Int -> Int\n'
                'fact 0 = 1\n'
                'fact n = n * fact (n - 1)\n\n'
                'sumList : List Int -> Int\n'
                'sumList [] = 0\n'
                'sumList (x :: xs) = x + sumList xs\n\n'
                'main = println "\\{fact 5}:\\{sumList [10, 20, 30]}"\n',
                '120:60\n',
            ),
            # 3. ADT Peano arithmetic
            (
                'data Nat = Z | S Nat\n'
                'toInt Z = 0\n'
                'toInt (S n) = 1 + toInt n\n'
                'addN Z b = b\n'
                'addN (S a) b = S (addN a b)\n'
                'main = println (toInt (addN (S (S Z)) (S (S (S Z)))))\n',
                '5\n',
            ),
            (
                emit_medaka('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'onlyZero 0 = 1\nmain = println (onlyZero 2)\n',
            'main = println undefined_symbol\n',
            'main = println "unclosed\n',
        ],
    ),
    'neyuki81053': (
        'neyuki',
        'Luau-inspired scripting language with exact bigints, pre-run static type checks, +=/!=/??, backtick {expr} interpolation, tables, and print / CPython WASI',
        'python',
        ['-B', '/tools/exp81053a.py', 'neyuki81053'],
        'https://github.com/neyuki-lang/neyuki',
        [
            # 1. Exact README bigint 2^100, +=, !=, ??, backtick interpolation
            (
                'local big = 2 ^ 100\n'
                'local total = 10\n'
                'total += 5\n'
                'local fallback = nil ?? "ok"\n'
                'if total != 0 then\n'
                '    print(`{big}:{total}:{fallback}`)\n'
                'end\n',
                '1267650600228229401496703205376:15:ok\n',
            ),
            # 2. Tables, methods `function T:method()`, for-in with continue
            (
                'local Box = { base = 10 }\n'
                'function Box:add(x)\n'
                '    return self.base + x\n'
                'end\n'
                'local arr = {2, 4, 6, 8}\n'
                'local acc = 0\n'
                'for _, v in arr do\n'
                '    if v == 4 then continue end\n'
                '    acc += v\n'
                'end\n'
                'print(Box:add(acc))\n',
                '26\n',
            ),
            # 3. Optional type annotations + closures + numeric for
            (
                'local n: number = 5\n'
                'local function make_f(k: number)\n'
                '    return function(x) return x + k end\n'
                'end\n'
                'local f = make_f(n)\n'
                'local s = 0\n'
                'for i = 1, 4 do\n'
                '    s += f(i)\n'
                'end\n'
                'print(s)\n',
                '30\n',
            ),
            (
                emit_neyuki('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'local n: number = "x"\nprint(n)\n',
            'if true then print(1)\n',
            'nosuchfn(1)\n',
        ],
    ),
    'obsl81053': (
        'ObSL',
        'Obliberry Scripting Language with struct, Object, arrays, switch/case, foreach, is type checks, try/catch/throw, and print/println / CPython WASI',
        'python',
        ['-B', '/tools/exp81053a.py', 'obsl81053'],
        'https://github.com/torkelicious/ObSL',
        [
            # 1. Structs with defaults, is type checks, switch/case, println
            (
                'struct Player {\n'
                '    health = 100;\n'
                '    name = "Hero";\n'
                '}\n'
                'var p = Player();\n'
                'if (p.health is number && p is object) {\n'
                '    switch (p.health) {\n'
                '        case 50:\n'
                '            println "half";\n'
                '        case 100:\n'
                '            println p.name + ":" + to_string(p.health);\n'
                '        default:\n'
                '            println "other";\n'
                '    }\n'
                '}\n',
                'Hero:100\n',
            ),
            # 2. Closures + negative array indexing + push/pop + foreach
            (
                'fn createAdder(amount) {\n'
                '    fn add(value) { return value + amount; }\n'
                '    return add;\n'
                '}\n'
                'var addFive = createAdder(5);\n'
                'var arr = [10, 20, 30];\n'
                'arr[-1] = 99;\n'
                'arr.push(addFive(10));\n'
                'var sum = 0;\n'
                'foreach (var n in arr) { sum += n; }\n'
                'println sum;\n',
                '144\n',
            ),
            # 3. try/catch, bitwise ops, for loop, print (no newline)
            (
                'try {\n'
                '    var x = sqrt("invalid");\n'
                '} catch (err) {\n'
                '    print "caught:";\n'
                '}\n'
                'var bits = (5 & 3) | (2 << 3);\n'
                'println bits;\n',
                'caught:17\n',
            ),
            (
                emit_obsl('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'throw("uncaught");\n',
            'assert(false, "boom");\n',
            'var x = ;\n',
        ],
    ),
    'vyto81053': (
        'vyto',
        'C-transpiled OOP language with class/extends/override, super, fn main(), closures (x) => expr, Map/arrays, and print() / CPython WASI',
        'python',
        ['-B', '/tools/exp81053a.py', 'vyto81053'],
        'https://github.com/vytolang/vyto',
        [
            # 1. Exact README Button extends Widget + override + closure callback
            (
                'class Widget {\n'
                '    id: string;\n'
                '    label: string;\n'
                '    fn init(id: string, label: string) {\n'
                '        this.id = id;\n'
                '        this.label = label;\n'
                '    }\n'
                '    virtual fn draw(indent: string) {\n'
                '        print(indent + this.label);\n'
                '    }\n'
                '}\n'
                'class Button extends Widget {\n'
                '    onClick: fn(Button);\n'
                '    override fn draw(indent: string) {\n'
                '        print(indent + "[ " + this.label + " ]");\n'
                '    }\n'
                '    fn click() {\n'
                '        this.onClick(this);\n'
                '    }\n'
                '}\n'
                'fn main() {\n'
                '    let ok = new Button("btn-ok", "OK");\n'
                '    ok.onClick = (b) => print("clicked: " + b.label);\n'
                '    ok.draw("  ");\n'
                '    ok.click();\n'
                '}\n',
                '  [ OK ]\nclicked: OK\n',
            ),
            # 2. Map<string, int>, arrays, slice, while loop
            (
                'fn main() {\n'
                '    let m = new Map<string, int>();\n'
                '    m.set("a", 10);\n'
                '    m.set("b", 20);\n'
                '    let xs: i32[] = [1, 2, 3];\n'
                '    xs.push(4);\n'
                '    let sub = xs.slice(1, 3);\n'
                '    print(str(m.get("a") + m.get("b")) + ":" + str(sub[0]) + ":" + str(xs.len));\n'
                '}\n',
                '30:2:4\n',
            ),
            # 3. super.init + recursion
            (
                'class Base {\n'
                '    v: int;\n'
                '    fn init(v: int) { this.v = v; }\n'
                '}\n'
                'class Child extends Base {\n'
                '    fn init(v: int) { super.init(v * 2); }\n'
                '}\n'
                'fn fact(n: int): int {\n'
                '    if (n <= 1) { return 1; }\n'
                '    return n * fact(n - 1);\n'
                '}\n'
                'fn main() {\n'
                '    let c = new Child(7);\n'
                '    print(str(c.v) + ":" + str(fact(5)));\n'
                '}\n',
                '14:120\n',
            ),
            (
                emit_vyto('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn helper() { return 1; }\n',
            'fn main() { let a = [1, 2]; print(a[5]); }\n',
            'fn main() { let x = ; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, vm, args, ref, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
