"""Build module for Queue Expansion Wave 810 Lane 25 (part25.csv)."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _escape_moshell_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
        elif c == '{':
            out.append('\\{')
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
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'));\n"


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _check_raw(raw):
    if not isinstance(raw, str) or not raw.isascii() or raw.count(D) != 1:
        raise ValueError('raw must be ASCII containing __INSERT_TABLE__ exactly once')


def emit_sema(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    prog = '(display "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_moshell(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    prog = (
        'printf \'%s%s%s\' "' + _escape_moshell_double(left) + '" \'' + D + '\' "' + _escape_moshell_double(right) + '"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_wrightlang(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    if raw.endswith('\n'):
        prog = 'use wright::io::println;\nfunc main() {\n    println("' + _escape_c_double(left) + D + _escape_c_double(right[:-1]) + '");\n}\n'
    else:
        prog = 'use wright::io::print;\nfunc main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_luavenuscompiler(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    prog = 'io.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_dpdlengine(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_swl(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    prog = 'func main() -> int {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n    <- 0;\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_lollypop(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    l_esc = _escape_c_double(left).replace('{{', '{" + "{')
    r_esc = _escape_c_double(right).replace('{{', '{" + "{')
    prog = '"' + l_esc + D + r_esc + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'sema81025': [
        'sema',
        'Scheme-like Lisp with TCO, closures, macros, modules, match, ->>, keywords/maps/vectors, rationals, f-strings / QuickJS WASI',
    ],
    'moshell81025': [
        'moshell',
        'Typed shell scripting language with var, Int/Float/Bool/String, while-match, $var/{expr} interpolation, methods / QuickJS WASI',
    ],
    'wrightlang81025': [
        'wright-lang',
        'Statically typed language with use, func, constrain refinement types, if/else, range for_each, println / QuickJS WASI',
    ],
    'luavenuscompiler81025': [
        'LuaVenusCompiler',
        'Venus dialect over Lua with fn, {} blocks, foreach-in, => lambdas, ++/--, compound assigns, ## comments / QuickJS WASI',
    ],
    'dpdlengine81025': [
        'DpdlEngine',
        'Dynamic Packet Definition Language (dpdl-lang) with typed vars, struct, class inheritance, func-end, for-endfor, if-fi / QuickJS WASI',
    ],
    'swl81025': [
        'swl',
        'Statically typed language with int/bool/char/string, alias, struct, member funcs (from), <- return, as[] casts / QuickJS WASI',
    ],
    'lollypop81025': [
        'lollypop',
        'Scala/SQL-hybrid language with val/var, def, class, ranges/foldLeft, dataframes, select-from-where-order, Matrix / QuickJS WASI',
    ],
}

refs = {
    'sema81025': 'https://github.com/sema-lisp/sema',
    'moshell81025': 'https://github.com/moshell-lang/moshell',
    'wrightlang81025': 'https://github.com/vcfxb/wright-lang',
    'luavenuscompiler81025': 'https://github.com/theFox6/LuaVenusCompiler',
    'dpdlengine81025': 'https://github.com/Dpdl-io/DpdlEngine',
    'swl81025': 'https://github.com/Miezekatze64/swl',
    'lollypop81025': 'https://github.com/ldaniels528/lollypop',
}

wrap = {
    'sema81025': emit_sema,
    'moshell81025': emit_moshell,
    'wrightlang81025': emit_wrightlang,
    'luavenuscompiler81025': emit_luavenuscompiler,
    'dpdlengine81025': emit_dpdlengine,
    'swl81025': emit_swl,
    'lollypop81025': emit_lollypop,
}

tests = {
    'sema81025': [
        (
            ';; Tail-recursive Fibonacci and rationals\n'
            '(define (fibonacci n)\n'
            '  (let loop ((i 0) (a 0) (b 1))\n'
            '    (if (= i n) a (loop (+ i 1) b (+ a b)))))\n'
            '(println (fibonacci 15))\n'
            '(println (+ 1/2 1/3))\n',
            '610\n5/6\n',
        ),
        (
            ';; Maps, destructuring, f-strings, and pipelines\n'
            '(define person {:name "Ada" :age 36 :langs ["Lisp" "Rust"]})\n'
            '(let (({:keys [name age]} person))\n'
            '  (println f"${name}:${age}:${(length (:langs person))}"))\n'
            '(define sq (->> (range 1 12) (filter even?) (map #(* % %)) (take 3)))\n'
            '(println sq)\n',
            'Ada:36:2\n(4 16 36)\n',
        ),
        (
            ';; Pattern matching with guards, macros, and modules\n'
            '(defmacro unless (test . body)\n'
            '  `(if ,test nil (begin ,@body)))\n'
            '(module utils (export classify)\n'
            '  (define (classify n)\n'
            '    (match n\n'
            '      (x when (> x 100) "big")\n'
            '      (x when (> x 0) "small")\n'
            '      (_ "zero"))))\n'
            '(unless false (display (format "~a/~a" (classify 150) (classify 0))))\n',
            'big/zero',
        ),
    ],
    'moshell81025': [
        (
            '// Typed variables, interpolation, and while-match\n'
            'var ARGS = ["-u", "alice", "-port", "8080"]\n'
            "var user = ''\n"
            'var port = 0\n'
            'while [ $# != 0 ] match {shift()} {\n'
            '    -u | --user => user = shift()\n'
            '    -port | --port => port = shift().parse_int().expect("Invalid port")\n'
            '    $arg => panic("Unknown argument $arg")\n'
            '}\n'
            'if $user.is_empty() || $port == 0 {\n'
            "    panic('No user specified')\n"
            '}\n'
            'echo "$user:{$port + 1}"\n',
            'alice:8081\n',
        ),
        (
            '// Functions, loops, and printf\n'
            'fn fact(n: Int) -> Int {\n'
            '    if n <= 1 { return 1 }\n'
            '    return n * fact(n - 1)\n'
            '}\n'
            'var i = 1\n'
            'var sum = 0\n'
            'while i <= 5 {\n'
            '    sum += fact(i)\n'
            '    i += 1\n'
            '}\n'
            "printf 'sum=%d' $sum\n",
            'sum=153',
        ),
        (
            '// String methods and conditional branching\n'
            "var raw = '  42  '\n"
            'var n = raw.trim().parse_int().expect("bad int")\n'
            'if n % 2 == 0 {\n'
            '    echo "even:$n"\n'
            '} else {\n'
            '    echo "odd:$n"\n'
            '}\n',
            'even:42\n',
        ),
    ],
    'wrightlang81025': [
        (
            '// FizzBuzz with refinement type constraint and range for_each\n'
            'use wright::io::println;\n'
            'type FizzBuzzInteger = integer constrain |i| { i <= 100 && i >= 0 };\n'
            'func fizzbuzz(i: FizzBuzzInteger) {\n'
            '    if i % 15 == 0 { println("FizzBuzz"); }\n'
            '    else if i % 5 == 0 { println("Buzz"); }\n'
            '    else if i % 3 == 0 { println("Fizz"); }\n'
            '    else { println(i); }\n'
            '}\n'
            'func main() {\n'
            '    (1..=15).for_each(fizzbuzz);\n'
            '}\n',
            '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
        ),
        (
            '// Recursive factorial and arithmetic\n'
            'use wright::io::println;\n'
            'func fact(n: integer) -> integer {\n'
            '    if n <= 1 { return 1; }\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'func main() {\n'
            '    println(fact(6));\n'
            '}\n',
            '720\n',
        ),
        (
            '// Inline closure in range for_each\n'
            'use wright::io::println;\n'
            'func main() {\n'
            '    (1..5).for_each(|x| { println(x * x); });\n'
            '}\n',
            '1\n4\n9\n16\n',
        ),
    ],
    'luavenuscompiler81025': [
        (
            '## foreach, fn, curly braces, and repeat/until\n'
            'do {\n'
            '    local tbl = {2, 1, 3, "test", "test2", 3}\n'
            '    fn findTest(t) {\n'
            '        repeat {\n'
            '            local found = false\n'
            '            local el = table.remove(t)\n'
            '            if el == "test" {\n'
            '                found = true\n'
            '            } else {\n'
            '                print(el)\n'
            '            }\n'
            '        } until found\n'
            '    }\n'
            '    findTest(tbl)\n'
            '}\n',
            '3\ntest2\n',
        ),
        (
            '## Lambdas (=>), ++/--, and compound assignments\n'
            'local result\n'
            'fn store_it(f) {\n'
            '    result = f(10, 6)\n'
            '}\n'
            'store_it((a, b) => {\n'
            '    return (a - b) * 2\n'
            '})\n'
            'local a = 0\n'
            'a += 2\n'
            'a -= 1\n'
            'a *= 8\n'
            'a /= 2\n'
            'a ^= 3\n'
            'a++\n'
            'local s = "v"\n'
            's .= ":" .. tostring(result) .. "," .. tostring(a)\n'
            'io.write(s)\n',
            'v:8,65',
        ),
        (
            '-- foreach over array and while loop\n'
            'local nums = {10, 20, 30}\n'
            'local total = 0\n'
            'foreach x in nums {\n'
            '    total += x\n'
            '}\n'
            'print(total)\n',
            '60\n',
        ),
    ],
    'dpdlengine81025': [
        (
            '# Class inheritance, constructors, super, and polymorphism\n'
            'class Vehicle {\n'
            '    string type\n'
            '    func Vehicle(string type_)\n'
            '        this.type = type_\n'
            '    end\n'
            '    func getType() string\n'
            '        return type\n'
            '    end\n'
            '    func getBrand()\n'
            '        return "unknown"\n'
            '    end\n'
            '}\n'
            'class Car : Vehicle {\n'
            '    string brand = null\n'
            '    func Car(string type, string brand)\n'
            '        super(type)\n'
            '        this.brand = brand\n'
            '    end\n'
            '    func getBrand()\n'
            '        return brand\n'
            '    end\n'
            '}\n'
            'class Car mycar("Jeep", "Mercedes")\n'
            'println(mycar.getType() + ":" + mycar.getBrand())\n',
            'Jeep:Mercedes\n',
        ),
        (
            '# Structs, for-endfor loop, and if-else-fi\n'
            'struct Story {\n'
            '    int id\n'
            '    string title\n'
            '}\n'
            'struct Story s\n'
            's.id = 7\n'
            's.title = "Dpdl"\n'
            'int i = 0\n'
            'int acc = 0\n'
            'for(i < 5)\n'
            '    acc = acc + i\n'
            '    i = i + 1\n'
            'endfor\n'
            'if(acc == 10)\n'
            '    print(s.title + ":" + s.id + ":" + acc)\n'
            'else\n'
            '    print("err")\n'
            'fi\n',
            'Dpdl:7:10',
        ),
        (
            '# Functions, strlen, typeof, and recursion\n'
            'func fact(int n) int\n'
            '    if(n <= 1)\n'
            '        return 1\n'
            '    fi\n'
            '    return n * fact(n - 1)\n'
            'end\n'
            'string msg = "abcde"\n'
            'println(fact(5) + ":" + strlen(msg) + ":" + typeof(msg))\n',
            '120:5:string\n',
        ),
    ],
    'swl81025': [
        (
            '// Structs, member functions (from), and <- return\n'
            'include "std.swl"\n'
            'struct Node {\n'
            '    int val;\n'
            '    int next;\n'
            '}\n'
            'func to_string(bool self) -> string from bool {\n'
            '    if (self) {\n'
            '        <- "true";\n'
            '    }\n'
            '    <- "false";\n'
            '}\n'
            'func main() -> int {\n'
            '    Node n = Node { val: 42; next: 0; };\n'
            '    bool ok = n.val == 42;\n'
            '    println(ok.to_string());\n'
            '    <- 0;\n'
            '}\n',
            'true\n',
        ),
        (
            '/* Casts, char literals, while loop, and += */\n'
            'func main() -> int {\n'
            '    int code = as[int, \'A\'];\n'
            '    int i = 0;\n'
            '    int sum = 0;\n'
            '    while (i < 5) {\n'
            '        i += 1;\n'
            '        sum += i;\n'
            '    }\n'
            '    print(code);\n'
            '    print(":");\n'
            '    print(sum);\n'
            '    <- 0;\n'
            '}\n',
            '65:15',
        ),
        (
            '// Recursive gcd and else-if chain\n'
            'func gcd(int a, int b) -> int {\n'
            '    if (b == 0) {\n'
            '        <- a;\n'
            '    } else if (a < b) {\n'
            '        <- gcd(b, a);\n'
            '    } else {\n'
            '        <- gcd(b, a % b);\n'
            '    }\n'
            '}\n'
            'func main() -> int {\n'
            '    println(gcd(84, 30));\n'
            '    <- 0;\n'
            '}\n',
            '6\n',
        ),
    ],
    'lollypop81025': [
        (
            '// Arrays, char range, foldLeft, and string interpolation\n'
            'val a = [1, 3, 5, 7].foldLeft(0, (x, y) => x + y)\n'
            "val letters = ['A' to 'D'].reverse()\n"
            'item = { sum: a, ch: letters[0] }\n'
            '"sum={{ item.sum }} ch={{ item.ch }}"\n',
            'sum=16 ch=D',
        ),
        (
            '// Dataframe literal, column projection, and SQL select\n'
            'val stocks =\n'
            '    |------------------------------|\n'
            '    | symbol | exchange | lastSale |\n'
            '    |------------------------------|\n'
            '    | XYZ    | AMEX     |    30.00 |\n'
            '    | ABC    | NYSE     |    60.00 |\n'
            '    | DNS    | AMEX     |    90.00 |\n'
            '    |------------------------------|\n'
            'val m = avg(stocks#lastSale)\n'
            "val top = select symbol from @stocks where exchange is 'AMEX' order by lastSale desc limit 1\n"
            'echo(m)\n'
            'echo(top)\n',
            '60\n|--------|\n| symbol |\n|--------|\n| DNS    |\n|--------|\n',
        ),
        (
            '// Matrix multiplication and user function def\n'
            'def sq(x) := x * x\n'
            'vector = [2, 1, 3]\n'
            'matrixA = new Matrix([\n'
            '  [1, 2, 3],\n'
            '  [4, 5, 6],\n'
            '  [7, 8, 9]\n'
            '])\n'
            'res = matrixA * vector\n'
            '"{{ res[0] }},{{ sq(5) }}"\n',
            '13,25',
        ),
    ],
}

bad = {
    'sema81025': [
        '(define x (+ 1 2',
        '(println unbound_sym)',
    ],
    'moshell81025': [
        'var x = 10\necho $missing_var\n',
        'panic("fatal error")\n',
    ],
    'wrightlang81025': [
        'use wright::io::println;\ntype Bounded = integer constrain |i| { i <= 10 && i >= 0 };\nfunc f(x: Bounded) { println(x); }\nfunc main() { f(99); }\n',
        'func main() { println("missing use"); }\n',
    ],
    'luavenuscompiler81025': [
        'fn broken( { print(1) }\n',
        'do { print("unclosed"\n',
    ],
    'dpdlengine81025': [
        'int x = 0\nraise(x, "must be nonzero")\n',
        'for(1 < 2)\n    println("missing endfor")\n',
    ],
    'swl81025': [
        'func main() -> int { <- 1; }\n',
        'func helper() -> void { }\n',
    ],
    'lollypop81025': [
        'val x = undefined_var + 1\n',
        'def broken(a := a + 1\n',
    ],
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp81025a_{k}.js'], tests[k], refs[k])
