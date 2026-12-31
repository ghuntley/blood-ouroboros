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


def _escape_karis_double(s):
    return _escape_c_double(s).replace('#', '\\#')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    i = 0
    while marker in left or marker in right:
        i += 1
        marker = f'@#{i}@'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


def emit_cplus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'int main(void) {\n'
        '    print("{}", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cplus81005')


def emit_d2lang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'd2lang81005')


def emit_kuru(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kuru wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import kuru(0.1)\n\n'
        'export fn() {\n'
        '    kuru.log("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'kuru81005')


def emit_yodascript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'yodascript81005')


def emit_fluorine(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('fluorine-rs wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'fluorine81005')


def emit_jink(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jink wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'jink81005')


def emit_zcompiler(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern printf(str | ...) -> int32\n'
        'proc main() {\n'
        '    printf("%s" | "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    ret 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'zcompiler81005')


def emit_karis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('karis wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '@main fn(){ print("' + _escape_karis_double(left) + D + _escape_karis_double(right) + '"); }@end;\n'
    return _make_source(raw, prog, 'karis81005')


wrap = {
    'cplus81005': emit_cplus,
    'd2lang81005': emit_d2lang,
    'kuru81005': emit_kuru,
    'yodascript81005': emit_yodascript,
    'fluorine81005': emit_fluorine,
    'jink81005': emit_jink,
    'zcompiler81005': emit_zcompiler,
    'karis81005': emit_karis,
}


SPECS = {
    'cplus81005': (
        'c-plus',
        'C+ systems language (class/RAII drop(), this->field, CTL containers, Safe-C *_s, try/catch, print/println) / CPython WASI',
        'https://github.com/haseeb-heaven/c-plus',
        [
            (
                '#include "stdlib/ctl/array.hp"\n'
                'class Counter {\n'
                '    int value;\n'
                '    Counter(int start) { this->value = start; }\n'
                '    void add(int amount) { this->value += amount; }\n'
                '    int get(void) { return this->value; }\n'
                '    void drop(void) { println("Counter drop value={}", this->value); }\n'
                '};\n'
                'int main(void) {\n'
                '    Counter counter = Counter(10);\n'
                '    counter.add(5);\n'
                '    println("counter={}", counter.get());\n'
                '    return 0;\n'
                '}\n',
                'counter=15\nCounter drop value=15\n',
            ),
            (
                '#include "stdlib/ctl/array.hp"\n'
                '#include "stdlib/ctl/vector.hp"\n'
                '#include "stdlib/ctl/string.hp"\n'
                '#include "stdlib/ctl/map.hp"\n'
                'int main(int argc, char **argv) {\n'
                '    (void)argv;\n'
                '    array<int, 3, stack> arr = {10, 20, 30};\n'
                '    println("Array: {}", arr);\n'
                '    vector<int, data_stack> nums;\n'
                '    nums.push(1);\n'
                '    nums.push(2);\n'
                '    size_t len = nums.length();\n'
                '    println("Vector: {} (len={})", nums, len);\n'
                '    string<arena> name = "Hello";\n'
                '    name.append(", C+!");\n'
                '    println("Greeting: {}", name);\n'
                '    map<int, int, arena> scores;\n'
                '    scores.insert({1, 95});\n'
                '    println("User 1 score: {}", scores.at(1));\n'
                '    size_t idx = (size_t)argc + 9u;\n'
                '    try {\n'
                '        println("{}", arr.at(idx));\n'
                '    } catch (Exception err) {\n'
                '        println("Caught: {}", err.message);\n'
                '    }\n'
                '    return 0;\n'
                '}\n',
                'Array: [10, 20, 30]\nVector: [1, 2] (len=2)\nGreeting: Hello, C+!\nUser 1 score: 95\nCaught: index 10 out of bounds (len=3)\n',
            ),
            (
                '#include "stdlib/safe/safe_alloc.h"\n'
                'int main(void) {\n'
                '    int *nums = (int *)calloc_s(4, sizeof(int));\n'
                '    if (!nums) return 1;\n'
                '    nums[0] = 42;\n'
                '    println("v={} count={} bytes={}", nums[0], ptr_count_s(nums), ptr_size_s(nums));\n'
                '    free_s(nums);\n'
                '    return 0;\n'
                '}\n',
                'v=42 count=4 bytes=16\n',
            ),
            (
                emit_cplus('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'class Bad { int value; int get(void) { return value; } }; int main(void) { Bad b; return b.get(); }\n',
            'int main(void) { int a[4] = {1,2,3,4}; return a[9]; }\n',
            'int main(void) { int *p = (int *)malloc_s(4); free_s(p); *p = 3; return 0; }\n',
        ],
    ),
    'd2lang81005': (
        'd2lang',
        'D2 strongly-typed inferred language (proc, type-inferred arrays, if/else, while, recursion, print/println) / CPython WASI',
        'https://github.com/dplassgit/d2lang',
        [
            (
                'PEGS = ["", "left", "center", "right"]\n'
                'printPeg: proc(peg: int) {\n'
                '  print PEGS[peg]\n'
                '}\n'
                'hanoi: proc(n: int, fromPeg: int, usingPeg: int, toPeg: int) {\n'
                '  if n != 0 {\n'
                '    hanoi(n - 1, fromPeg, toPeg, usingPeg)\n'
                '    print "Move disk from "\n'
                '    printPeg(fromPeg)\n'
                '    print " peg to "\n'
                '    printPeg(toPeg)\n'
                '    println " peg"\n'
                '    hanoi(n - 1, usingPeg, fromPeg, toPeg)\n'
                '  }\n'
                '}\n'
                'hanoi(2, 1, 2, 3)\n',
                'Move disk from left peg to center peg\nMove disk from left peg to right peg\nMove disk from center peg to right peg\n',
            ),
            (
                'fib: proc(n: int) : int {\n'
                '  if n <= 1 {\n'
                '    return n\n'
                '  }\n'
                '  return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'i = 0\n'
                'while i < 6 {\n'
                '  print fib(i)\n'
                '  if i < 5 { print "," }\n'
                '  i = i + 1\n'
                '}\n'
                'println ""\n',
                '0,1,1,2,3,5\n',
            ),
            (
                'nums = [10, 20, 30]\n'
                'nums[1] = nums[0] + nums[2]\n'
                'println nums[1]\n',
                '40\n',
            ),
            (
                emit_d2lang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'println unknown_var\n',
            'x = 10 / 0\nprintln x\n',
            'a = [1, 2]\nprintln a[5]\n',
        ],
    ),
    'kuru81005': (
        'kuru',
        'Kuru Set-oriented language (import/export fn, Set ranges/unions/intersections, enum/match, partial closures, kuru.log) / CPython WASI',
        'https://github.com/kuru-lang/kuru',
        [
            (
                'import kuru(0.1)\n'
                'import kuru[Set]\n'
                'export fn() {\n'
                '    let set: Set(4)\n'
                '    kuru.log(set)\n'
                '    let inter = {-1:1} & {0 | 2 | 5}\n'
                '    kuru.log(inter)\n'
                '    let v = 7\n'
                '    if v = 0:15 {\n'
                '        kuru.log("in_range")\n'
                '    } else {\n'
                '        kuru.log("out")\n'
                '    }\n'
                '}\n',
                'Set(4)\n{0}\nin_range\n',
            ),
            (
                'import kuru(0.1)\n'
                'fn takes_function(func: Fn(Int, Text) -> Text) -> Text {\n'
                '    return func(5, "hello")\n'
                '}\n'
                'fn my_function(a: Int, b: Float, c: Text) -> Text {\n'
                '    "".cat(a).cat("-").cat(b).cat("-").cat(c)\n'
                '}\n'
                'export fn() {\n'
                '    kuru.log(takes_function(fn => my_function(_, 3.14, _)))\n'
                '}\n',
                '5-3.14-hello\n',
            ),
            (
                'import kuru(0.1)\n'
                'enum Opt[T]\n'
                '    | None\n'
                '    | Some[T]\n'
                'export fn() {\n'
                '    let x = Some(42)\n'
                '    match x {\n'
                '        Some(n) => kuru.log(n),\n'
                '        _ => kuru.log("none")\n'
                '    }\n'
                '}\n',
                '42\n',
            ),
            (
                emit_kuru('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'import kuru(0.1)\nfn helper() { kuru.log("no export") }\n',
            'import kuru(0.1)\nexport fn() {\n    let x = 10\n    if x == 10 { kuru.log("bad") }\n}\n',
            'import kuru(0.1)\nexport fn() {\n    match 99 {\n        1 => kuru.log("one")\n    }\n}\n',
        ],
    ),
    'yodascript81005': (
        'YodaScript',
        'YodaScript postfix stack reference language ($var/let/=/ := /~, macros {...}/@, cond/while/repeat, lambda, List, define, print) / CPython WASI',
        'https://github.com/dvtate/YodaScript',
        [
            (
                '$a let 5 =\n'
                '$b let ;\n'
                '$b $a :=\n'
                '$b 1.23 =\n'
                '$a print " " print\n'
                '$c let $b ~ =\n'
                '$b $c == print " " print\n'
                '$b ~ $c ~ == print "\\n" print\n',
                '1.23 0 1\n',
            ),
            (
                '$n let 0 =\n'
                '{\n'
                '    $n ++\n'
                '    $n "," + print\n'
                '} { $n 5 < } while\n'
                '"|" print\n'
                '{ "x" print } 3 repeat\n'
                '"\\n" print\n',
                '1,2,3,4,5,|xxx\n',
            ),
            (
                '$add { $v1 $v2 + return } ($v1, $v2) lambda =\n'
                '(10, 20) $add @ print " " print\n'
                '$gpa let 3 =\n'
                '{\n'
                '    { "low" print }\n'
                '    { "great" print } $gpa 3 >=\n'
                '    { "wow" print } $gpa 4 >=\n'
                '} cond\n'
                '"\\n" print\n',
                '30 great\n',
            ),
            (
                emit_yodascript('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'print\n',
            '10 0 /\n',
            '5 6 =\n',
        ],
    ),
    'fluorine81005': (
        'fluorine-rs',
        'fluorine-rs functional STLC language (enum ADTs, match, lambdas, trait/impl method dispatch, println) / CPython WASI',
        'https://github.com/imkiva/fluorine-rs',
        [
            (
                'enum Expr {\n'
                '    Add(Expr, Expr),\n'
                '    Sub(Expr, Expr),\n'
                '    Mul(Expr, Expr),\n'
                '    Div(Expr, Expr),\n'
                '    Lit(Number),\n'
                '}\n'
                'let eval = { expr ->\n'
                '    match expr {\n'
                '        Add(l, r) => eval(l) + eval(r),\n'
                '        Sub(l, r) => eval(l) - eval(r),\n'
                '        Mul(l, r) => eval(l) * eval(r),\n'
                '        Div(l, r) => eval(l) / eval(r),\n'
                '        Lit(n)    => n,\n'
                '    }\n'
                '}\n'
                'let tree = Mul(Add(Lit(1), Lit(8)), Lit(10))\n'
                'println(eval(tree))\n',
                '90\n',
            ),
            (
                'enum Data {\n'
                '    EmptyData,\n'
                '}\n'
                'trait Greet {\n'
                '    let greeting: (self, name: String) -> Unit\n'
                '}\n'
                'trait Call {\n'
                '    let call: (self, unit: Unit) -> Unit\n'
                '}\n'
                'impl Greet for Data {\n'
                '    let greeting = { self, name -> println("hello " + name) }\n'
                '}\n'
                'impl<T: Greet> Call for T {\n'
                '    let call = { self, _ -> self.greeting("fluorine") }\n'
                '}\n'
                'let data = EmptyData()\n'
                'data.call(())\n',
                'hello fluorine\n',
            ),
            (
                'let fact = { n ->\n'
                '    if n <= 1 { 1 } else { n * fact(n - 1) }\n'
                '}\n'
                'println(fact(6))\n',
                '720\n',
            ),
            (
                emit_fluorine('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'enum Box { Val(Number), Empty }\nmatch Empty() { Val(x) => println(x) }\n',
            'let f = { x, y -> x + y }\nprintln(f(1))\n',
            'enum A { MkA }\nlet a = MkA()\na.missing()\n',
        ],
    ),
    'jink81005': (
        'jink',
        'Jink functional/OOP language (const/let, fun/inline/default args, type/cls, for/while/break/continue, print) / CPython WASI',
        'https://github.com/jink-lang/jink',
        [
            (
                'fun fib(int number) {\n'
                '  if (number <= 1) return number\n'
                '  return fib(number - 2) + fib(number - 1)\n'
                '}\n'
                'fun test(let a: 5) {\n'
                '  print(a);\n'
                '}\n'
                'print(fib(10));\n'
                'test();\n',
                '55\n5\n',
            ),
            (
                'type Address = {\n'
                '  street: string,\n'
                '  city: string,\n'
                '  state: string,\n'
                '  zip: int\n'
                '}\n'
                'pub cls Business = {\n'
                '  string name\n'
                '  Address address\n'
                '  fun new(string name, Address addr) -> self {\n'
                '    self.name = name\n'
                '    self.address = addr\n'
                '  }\n'
                '  pub fun get_address() -> Address {\n'
                '    return self.address\n'
                '  }\n'
                '}\n'
                'const business = Business("Jink", {\n'
                '  street: "1234 Jink St.",\n'
                '  city: "Jinkville",\n'
                '  state: "Jinkland",\n'
                '  zip: 12345\n'
                '})\n'
                'print(business.get_address().city)\n',
                'Jinkville\n',
            ),
            (
                'let total = 0;\n'
                'for (let i = 0; i < 6; i++) {\n'
                '  if (i == 2) continue;\n'
                '  if (i == 5) break;\n'
                '  total += i;\n'
                '}\n'
                'print(total);\n',
                '8\n',
            ),
            (
                emit_jink('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'const x = 1; x = 2;\n',
            'print(missing_name);\n',
            'print(10 / 0);\n',
        ],
    ),
    'zcompiler81005': (
        'z-compiler',
        'Z-lang compiled language (proc/ret, pipe-separated args/for-clauses, -> assign, cn constants, if/eif/else, pointers, extern printf) / CPython WASI',
        'https://github.com/Tejeda009/z-compiler',
        [
            (
                'extern printf(str | ...) -> int32\n'
                'proc add(int32 a | int32 b) -> int32 {\n'
                '    ret a + b\n'
                '}\n'
                'proc main() {\n'
                '    int32 sum -> 0\n'
                '    for (int32 i -> 0 | i < 5 | i + 1) {\n'
                '        sum -> add(sum | i)\n'
                '    }\n'
                '    printf("sum=%d\\n" | sum)\n'
                '    ret 0\n'
                '}\n',
                'sum=10\n',
            ),
            (
                'extern printf(str | ...) -> int32\n'
                'proc inc(int32* p) -> int32 {\n'
                '    *p -> *p + 1\n'
                '    ret 0\n'
                '}\n'
                'proc main() {\n'
                '    int32 x -> 0\n'
                '    inc(&x)\n'
                '    inc(&x)\n'
                '    inc(&x)\n'
                '    printf("x=%d\\n" | x)\n'
                '    ret 0\n'
                '}\n',
                'x=3\n',
            ),
            (
                'extern printf(str | ...) -> int32\n'
                'cn int32 LIM -> 10\n'
                'proc main() {\n'
                '    str a -> "hello"\n'
                '    str b -> " world"\n'
                '    if (LIM < 5) {\n'
                '        printf("lt\\n")\n'
                '    } eif (LIM == 10) {\n'
                '        printf("%s!\\n" | a + b)\n'
                '    } else {\n'
                '        printf("gt\\n")\n'
                '    }\n'
                '    ret 0\n'
                '}\n',
                'hello world!\n',
            ),
            (
                emit_zcompiler('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'proc main() {\n    cn int32 K -> 1\n    K -> 2\n    ret 0\n}\n',
            'proc main() {\n    printf("no extern")\n    ret 0\n}\n',
            'proc helper() -> int32 { ret 1 }\n',
        ],
    ),
    'karis81005': (
        'karis-programming-language',
        'Karis statically typed language (@int/@string/@unit, let fn, @main fn(){...}@end;, recursion, #ident interpolation, print) / CPython WASI',
        'https://github.com/mkdprime/karis-programming-language',
        [
            (
                'let factorial @int = fn(n @int){\n'
                '    if n == 1 {\n'
                '        return 1;\n'
                '    };\n'
                '    return n * factorial(n - 1);\n'
                '};\n'
                'let fibonacci @int = fn(n @int){\n'
                '    if n == 0 { return 0; };\n'
                '    if n == 1 || n == 2 { return 1; };\n'
                '    return fibonacci(n - 1) + fibonacci(n - 2);\n'
                '};\n'
                '@main fn(){\n'
                '    print(factorial(5));\n'
                '    print(fibonacci(7));\n'
                '}@end;\n',
                '120\n13\n',
            ),
            (
                'let max @int = fn(x @int, y @int){\n'
                '    if x > y {\n'
                '        return x;\n'
                '    };\n'
                '    return y;\n'
                '};\n'
                'let printer @unit = fn(name @string){\n'
                '    print("Name #name");\n'
                '};\n'
                '@main fn(){\n'
                '    let a @int = 5;\n'
                '    let b @int = 7;\n'
                '    print(max(a, b));\n'
                '    printer("Karis");\n'
                '}@end;\n',
                '7\nName Karis\n',
            ),
            (
                '@main fn(){\n'
                '    let offset @int = 10;\n'
                '    let shift @int = fn(x @int){\n'
                '        return x + offset;\n'
                '    };\n'
                '    print(shift(32));\n'
                '}@end;\n',
                '42\n',
            ),
            (
                emit_karis('a"b\\c\nd\n#x\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\n#x\nZ\n',
            ),
        ],
        [
            '// comments not allowed\n@main fn(){ print(1); }@end;\n',
            '@main fn(){ let x @int = 3.14; print(x); }@end;\n',
            '@main fn(){ print("a" + "b"); }@end;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81005a.py', k], tests, ref)
