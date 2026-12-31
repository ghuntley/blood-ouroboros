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


def _esc_c_double(s, esc_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif esc_dollar and c == '$':
            out.append('\\$')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _esc_backstage(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '{':
            out.append('{{')
        elif c == '}':
            out.append('}}')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def emit_artic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() -> i32 {\n'
        f'    print("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n'
        '    0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'artic81028')


def emit_backstage(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '[relay]\n'
        'config AutoLineBreak=0\n'
        f': `{_esc_backstage(left)}{D}{_esc_backstage(right)}`\n'
    )
    return _make_source(raw, prog, 'backstage81028')


def emit_zeralang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ZeraLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'show "{_esc_c_double(left)}{D}{_esc_c_double(right)}"\n'
    return _make_source(raw, prog, 'zeralang81028')


def emit_exsecutor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'publica functio initium(m: Christus) -> u8 {\n'
        f'    imprime_gutenbergio(ambitus, "{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n'
        '    redde 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'exsecutor81028')


def emit_dunamis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'write("{_esc_c_double(left, esc_dollar=True)}{D}{_esc_c_double(right, esc_dollar=True)}");\n'
    return _make_source(raw, prog, 'dunamis81028')


def emit_locque(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import io as IO\n'
        'module table::relay contains\n'
        '  define transparent main as compute\n'
        f'    perform (IO::print "{_esc_c_double(left)}{D}{_esc_c_double(right)}")\n'
        '  end\n'
        'end\n'
    )
    return _make_source(raw, prog, 'locque81028')


def emit_oxie(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fun main() {\n'
        f'    print("{_esc_c_double(left, esc_dollar=True)}{D}{_esc_c_double(right, esc_dollar=True)}")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'oxie81028')


def emit_wingra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'$IO.Write("{_esc_c_double(left)}{D}{_esc_c_double(right)}")\n'
    return _make_source(raw, prog, 'wingra81028')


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
    'artic81028': emit_artic,
    'backstage81028': emit_backstage,
    'zeralang81028': emit_zeralang,
    'exsecutor81028': emit_exsecutor,
    'dunamis81028': emit_dunamis,
    'locque81028': emit_locque,
    'oxie81028': emit_oxie,
    'wingra81028': emit_wingra,
}


# ---------------------------------------------------------------------------
# Language Specifications (Tests, Negative Controls, Labels, Refs)
# ---------------------------------------------------------------------------

SPECS = {
    'artic81028': (
        'artic',
        'Polymorphic functional/imperative systems language (fn, struct/update, enum/match, mod/use, for-range generators) / CPython WASI',
        'https://github.com/AnyDSL/artic',
        [
            (
                'struct Pair { x: i32 = 1, y: i64 = 3 }\n'
                'struct S[T] { elem: T }\n'
                'fn select[T](cond: bool, a: T, b: T) -> T {\n'
                '    if cond { a } else { b }\n'
                '}\n'
                'fn main() -> i32 {\n'
                '    let s = S[i32] { elem = select[i32](true, 42, 99) };\n'
                '    let p = Pair { y = 10 };\n'
                '    let q = p .{ y = 25 };\n'
                '    let v = match q { Pair { x = x_, y = y_ } => x_ + y_ };\n'
                '    println(s.elem, ":", v);\n'
                '    0\n'
                '}\n',
                '42:26\n',
            ),
            (
                'enum Opt { None, Some(i32) }\n'
                'fn sum_opt(o: Opt) -> i32 {\n'
                '    if let Opt::Some(v) = o { v * 2 } else { 0 }\n'
                '}\n'
                'fn main() -> i32 {\n'
                '    let t = (10, 20);\n'
                '    let (_, b) = t;\n'
                '    let arr = [5; 3];\n'
                '    println(sum_opt(Opt::Some(b)), "-", sum_opt(Opt::None), "-", arr[1]);\n'
                '    0\n'
                '}\n',
                '40-0-5\n',
            ),
            (
                'fn @range(body: fn(i32) -> ()) {\n'
                '    fn loop(beg: i32, end: i32) -> () {\n'
                '        if beg < end {\n'
                '            @body(beg);\n'
                '            loop(beg + 1, end)\n'
                '        }\n'
                '    }\n'
                '    loop\n'
                '}\n'
                'mod A {\n'
                '    use super::C;\n'
                '    fn foo() = C::baz();\n'
                '}\n'
                'mod C {\n'
                '    fn baz() = 7;\n'
                '}\n'
                'fn main() -> i32 {\n'
                '    for i in range(1, 5) {\n'
                '        print(i);\n'
                '    }\n'
                '    print(":", A::foo());\n'
                '    0\n'
                '}\n',
                '1234:7',
            ),
            (
                emit_artic('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'fn main() -> i32 { missing_fn() }\n',
            'fn broken( { }\n',
            'fn helper() -> i32 { 1 }\n',
        ],
    ),
    'backstage81028': (
        'backstage',
        'Three-speed automation scripting language ([task] sections, set tags, interpolation, L:/G:, from/for/while, :) / CPython WASI',
        'https://github.com/pyrustic/backstage',
        [
            (
                '[task1]\n'
                'set acc (int) = 0\n'
                'from 1 to 5\n'
                '    set acc (int) = {acc} + {R}\n'
                'if acc == 15\n'
                '    : sum={acc}\n'
                'else\n'
                '    : bad\n',
                'sum=15\n',
            ),
            (
                '[main]\n'
                'set colors (list) = `red green blue`\n'
                'set colors[0] = `gold`\n'
                'set info (dict) = `name="Ada" age=36`\n'
                'for item in colors\n'
                '    : {N}:{item}\n'
                ': {info.name}-{info.age}\n',
                '0:gold\n1:green\n2:blue\nAda-36\n',
            ),
            (
                '[root]\n'
                'set msg = `alpha`\n'
                'expose msg\n'
                '& _worker beta\n'
                ': ret={R} g={G:msg}\n'
                '[_worker]\n'
                'set a = {ARGS[0]}\n'
                'set out = `{G:msg}-{a}`\n'
                'return out\n',
                'ret=alpha-beta g=alpha\n',
            ),
            (
                emit_backstage('a{x}`b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a{x}`b\\c\nZ\nd\n',
            ),
        ],
        [
            'no section header here\n: fail\n',
            '[t]\nfail\n',
            '[t]\nassert 1 == 2\n',
        ],
    ),
    'zeralang81028': (
        'ZeraLang',
        'Bi-modal OOP scripting language (class/extends/construct, func, lambdas, try/catch/throw, show) / CPython WASI',
        'https://github.com/Thee-who-is-infinite-ANANT/ZeraLang',
        [
            (
                'class Animal {\n'
                '    field name\n'
                '    field sound\n'
                '    construct(name, sound) {\n'
                '        self.name = name\n'
                '        self.sound = sound\n'
                '    }\n'
                '    func describe() {\n'
                '        return self.name + " says " + self.sound\n'
                '    }\n'
                '}\n'
                'class Dog extends Animal {\n'
                '    field breed\n'
                '    construct(name, breed) {\n'
                '        self.name = name\n'
                '        self.sound = "Woof"\n'
                '        self.breed = breed\n'
                '    }\n'
                '    func fetch() {\n'
                '        return self.name + ":" + self.breed\n'
                '    }\n'
                '}\n'
                'dog = Dog("Rex", "Labrador")\n'
                'show dog.describe()\n'
                'show dog.fetch()\n',
                'Rex says Woof\nRex:Labrador\n',
            ),
            (
                'func fact(n) {\n'
                '    if (n <= 1) {\n'
                '        return 1\n'
                '    }\n'
                '    return n * fact(n - 1)\n'
                '}\n'
                'try {\n'
                '    throw "oops"\n'
                '} catch (err) {\n'
                '    show err + ":" + fact(5)\n'
                '}\n',
                'oops:120\n',
            ),
            (
                'xs = [1, 2, 3, 4]\n'
                'ys = map(xs, (n) => n * 3)\n'
                'i = 0\n'
                'total = 0\n'
                'while (i < len(ys)) {\n'
                '    total += ys[i]\n'
                '    i += 1\n'
                '}\n'
                'show ys\n'
                'show total\n',
                '[3, 6, 9, 12]\n30\n',
            ),
            (
                emit_zeralang('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'throw "uncaught"\n',
            'show undefined_symbol\n',
            'class Broken {\n',
        ],
    ),
    'exsecutor81028': (
        'exsecutor',
        'Latin-lexicon capability systems language (publica functio, initium, redde, ambitus, aut/sursum/deorsum, acies, sicut) / CPython WASI',
        'https://github.com/ALH477/exsecutor',
        [
            (
                'publica functio saluta() -> textus {\n'
                '    redde "Ave, mundus.\n'
                'Hodie incipimus.";\n'
                '}\n'
                'publica functio initium(m: Christus) -> u8 {\n'
                '    imprime_gutenbergio(ambitus, saluta());\n'
                '    redde 0;\n'
                '}\n',
                'Ave, mundus.\nHodie incipimus.',
            ),
            (
                '@transitus struct Frame {\n'
                '    tag: u8,\n'
                '    val: u32,\n'
                '}\n'
                'functio encode(x: u32) -> u32 {\n'
                '    firma f = Frame { tag = 0x5A, val = (x sursum 4) aut 0x0F };\n'
                '    redde ((f.tag sicut u32) + f.val) deorsum 1;\n'
                '}\n'
                'publica functio initium(m: Christus) -> u8 {\n'
                '    imprime_gutenbergio(ambitus, encode(0x12) sicut textus);\n'
                '    redde 0;\n'
                '}\n',
                '196',
            ),
            (
                'publica functio initium(m: Christus) -> u8 {\n'
                '    firma a = acies<f32, 4>(1.0, 2.0, 3.0, 4.0);\n'
                '    firma b = acies<f32, 4>(10.0, 20.0, 30.0, 40.0);\n'
                '    firma c = a + b;\n'
                '    firma i: i32 = 0;\n'
                '    firma acc: i32 = 0;\n'
                '    dum i < 4 {\n'
                '        acc = acc + (c[i] sicut i32);\n'
                '        i = i + 1;\n'
                '    }\n'
                '    imprime_gutenbergio(ambitus, acc sicut textus);\n'
                '    redde 0;\n'
                '}\n',
                '110',
            ),
            (
                emit_exsecutor('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'publica functio non_initium() -> u8 { redde 0; }\n',
            'publica functio initium(m: Christus) -> u8 { imprime_gutenbergio(m, "nope"); redde 0; }\n',
            'publica functio initium(m: Christus) -> u8 { redde ; }\n',
        ],
    ),
    'dunamis81028': (
        'Dunamis',
        'Interpreted general-purpose scripting language (fx, obj, enum, for, ternary, iterate-with, write/cout, string methods) / CPython WASI',
        'https://github.com/TechPenguineer/Dunamis',
        [
            (
                '### Greeting and string transformations\n'
                'fx say_name(str name) {\n'
                '    cout("Hello, $(name)!");\n'
                '}\n'
                'say_name("Dunamis");\n'
                'str up = toUppercase("abc");\n'
                'str lo = toLowercase("XYZ");\n'
                'cout(strcmb(up, lo));\n'
                'cout(strcmp("Hello", "hello"));\n',
                'Hello, Dunamis!\nABCxyz\n0\n',
            ),
            (
                'obj car = { int price = 2000; str colour = "Red"; }\n'
                'enum { Low, High } tier;\n'
                'int sum = 0;\n'
                'for (int i = 0; i < 5; i+=1) {\n'
                '    sum += i;\n'
                '}\n'
                'str label = sum > 5 ? car.colour : "Blue";\n'
                'write(label);\n'
                'write(":");\n'
                'write(car.price + tier.High);\n',
                'Red:2001',
            ),
            (
                'fx print_list(list l) {\n'
                '    fx list_printer(str e) {\n'
                '        write("[");\n'
                '        write(e);\n'
                '        write("]");\n'
                '    }\n'
                '    iterate l with list_printer;\n'
                '}\n'
                'print_list(["apple", "pear", "banana"]);\n',
                '[apple][pear][banana]',
            ),
            (
                emit_dunamis('a$b"c\\d\n__INSERT_TABLE__\ne\n').replace(D, 'Z'),
                'a$b"c\\d\nZ\ne\n',
            ),
        ],
        [
            'fx broken( {\n',
            'write(missing_var);\n',
            'int x = ;\n',
        ],
    ),
    'locque81028': (
        'locque',
        'Dependently-typed value/computation language (module/import, data/match, function, compute/perform, IO::print, S::concat) / CPython WASI',
        'https://github.com/jaggederest/locque',
        [
            (
                'import io as IO\n'
                'import string as S\n'
                'module examples::hello contains\n'
                '  define transparent main as compute\n'
                '    perform (IO::println (S::concat "hello, " "world"))\n'
                '  end\n'
                'end\n',
                'hello, world\n',
            ),
            (
                'import io as IO\n'
                'import string as S\n'
                'module examples::maybe contains\n'
                '  define transparent Option as data A Type0 in Type0\n'
                '    case Option::none of-type Option A\n'
                '    case Option::some of-type for-all x as A to Option A\n'
                '  end\n'
                '  define transparent get-or as\n'
                '    function A Type0 fallback A opt (Option A) returns A value\n'
                '      match opt of-type (Option A) as ignored returns A\n'
                '        case Option::none as fallback\n'
                '        case Option::some with x A as x\n'
                '      end\n'
                '    end\n'
                '  define transparent main as compute\n'
                '    perform (IO::println (get-or String "def" Option::none))\n'
                '    perform (IO::println (get-or String "def" (Option::some "val")))\n'
                '  end\n'
                'end\n',
                'def\nval\n',
            ),
            (
                'import io as IO\n'
                'import nat as N\n'
                'import string as S\n'
                'module examples::calc contains\n'
                '  define transparent List as data A Type0 in Type0\n'
                '    case List::nil of-type List A\n'
                '    case List::cons of-type for-all h as A to List A\n'
                '  end\n'
                '  define transparent sum-list as\n'
                '    function xs (List Nat) returns Nat value\n'
                '      match xs of-type (List Nat) as ignored returns Nat\n'
                '        case List::nil as 0\n'
                '        case List::cons with h Nat tail (List Nat) as (N::add h (sum-list tail))\n'
                '      end\n'
                '    end\n'
                '  define transparent main as compute\n'
                '    perform (IO::print (S::from-nat (sum-list (List::cons 10 (List::cons 32 List::nil)))))\n'
                '  end\n'
                'end\n',
                '42',
            ),
            (
                emit_locque('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'module bad::m contains\n  define transparent x as compute\n',
            'import io as IO\nmodule m contains\n  define transparent helper as function x Int returns Int value x end\nend\n',
            'import nonexistent as X\n',
        ],
    ),
    'oxie81028': (
        'oxie',
        'Kotlin/TS-syntax Rust-ecosystem language (val/var, fun, data class, error enum, throws, when, filter/sum_of, interpolation) / CPython WASI',
        'https://github.com/oxie-lang/oxie',
        [
            (
                'error enum BankError {\n'
                '    Insufficient(needed: u64, available: u64) = "need $needed, have $available"\n'
                '    Frozen = "account is frozen"\n'
                '}\n'
                'data class Account(owner: String, balance: u64 = 0, frozen: bool = false) {\n'
                '    fun deposit(amount: u64) { balance += amount }\n'
                '    fun withdraw(amount: u64): u64 throws BankError {\n'
                '        if (frozen) throw BankError.Frozen\n'
                '        if (amount > balance) throw BankError.Insufficient(amount, balance)\n'
                '        balance -= amount\n'
                '        balance\n'
                '    }\n'
                '    override fun toString() = "$owner: $balance"\n'
                '}\n'
                'fun main() {\n'
                '    var account = Account("Ada")\n'
                '    account.deposit(100)\n'
                '    when (account.withdraw(250)) {\n'
                '        Ok(left) -> println("withdrew, $left left")\n'
                '        Err(e) -> println("failed: $e")\n'
                '    }\n'
                '    println("$account")\n'
                '}\n',
                'failed: need 250, have 100\nAda: 100\n',
            ),
            (
                'fun classify(x: i32): String {\n'
                '    when (x) {\n'
                '        1, 2 -> "low"\n'
                '        in 3..=9 -> "mid"\n'
                '        else -> "high"\n'
                '    }\n'
                '}\n'
                'fun main() {\n'
                '    val xs = [1, 2, 3, 4, 5]\n'
                '    val total = xs.filter { it > 2 }.sum_of { it * 2 }\n'
                '    val opt = null\n'
                '    val name = opt ?: classify(5)\n'
                '    println("${name}:${total}")\n'
                '}\n',
                'mid:24\n',
            ),
            (
                'fun fib(n: i32): i32 {\n'
                '    if (n <= 1) n else fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'fun main() {\n'
                '    var acc = 0\n'
                '    for (i in [1, 2, 3, 4, 5, 6]) {\n'
                '        acc += fib(i)\n'
                '    }\n'
                '    print("fibsum=$acc")\n'
                '}\n',
                'fibsum=20',
            ),
            (
                emit_oxie('a$b"c\\d\n__INSERT_TABLE__\ne\n').replace(D, 'Z'),
                'a$b"c\\d\nZ\ne\n',
            ),
        ],
        [
            'fun main() {\n    val x = 1\n    x = 2\n}\n',
            'fun main() {\n    throw "boom"\n}\n',
            'fun broken( {\n',
        ],
    ),
    'wingra81028': (
        'wingra',
        'Indentation-based procedural language (::Func/=> out-params, ?, ?:, backtick lambdas, $Set, $List.Where, $IO.Write) / CPython WASI',
        'https://github.com/mercurywave/wingra',
        [
            (
                '::CustomersWhoBought(product, ?atleast => customers)\n'
                '    atleast ?: 1\n'
                '    @set : $Set.New()\n'
                '    using Set\n'
                '    for @order of ^AllOrders.$List.Where(`it.isComplete`)\n'
                '        if (order.items[product] ? 0) >= atleast\n'
                '            set.$Add(order.customer)\n'
                '    customers : set.$ToList()\n'
                'AllOrders : [{"isComplete": true, "customer": "Ada", "items": {"tea": 2}}, {"isComplete": false, "customer": "Bob", "items": {"tea": 5}}, {"isComplete": true, "customer": "Cy", "items": {"tea": 1}}]\n'
                'res : ::CustomersWhoBought("tea", 2)\n'
                '$IO.WriteLine(res)\n',
                '[Ada]\n',
            ),
            (
                '::DivMod(a, b => q, r)\n'
                '    q : a / b\n'
                '    r : a % b\n'
                'quot, rem : ::DivMod(17, 5)\n'
                'if quot > 2\n'
                '    $IO.Write("q=" + quot + ",r=" + rem)\n'
                'else\n'
                '    $IO.Write("small")\n',
                'q=3,r=2',
            ),
            (
                'nums : [1, 2, 3, 4, 5, 6]\n'
                'evens : nums.$List.Where(`it % 2 == 0`).$List.Map(`it * 10`)\n'
                'i : 0\n'
                'acc : 0\n'
                'while i < 3\n'
                '    acc : acc + evens[i]\n'
                '    i : i + 1\n'
                '$IO.WriteLine(acc)\n',
                '120\n',
            ),
            (
                emit_wingra('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'if true\n  bad\n   indent\n',
            '::Missing()\n',
            '$IO.Write(undefined_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81028a.py', k], tests, ref)
