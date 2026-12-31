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


def _escape_py_single(s):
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


def _pick_slot(t):
    slot = '@@SLOT31@@'
    while slot in t:
        slot = '@' + slot + '@'
    return slot


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    slot = _pick_slot(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(left)
        + slot
        + _escape_js_single(right)
        + "').split('"
        + slot
        + "').join('"
        + D
        + "'));\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    slot = _pick_slot(t)
    res = (
        "print(('"
        + _escape_py_single(left)
        + slot
        + _escape_py_single(right)
        + "').replace('"
        + slot
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_gossamer(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = 'fn main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, body, 'gossamer81031')


def emit_fusionjava(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = '(display "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, body, 'fusionjava81031')


def emit_nili(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nili print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = 'func main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, body, 'nili81031')


def emit_gl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GL expression wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, body, 'gl81031')


def emit_nearoh(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nearoh print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, body, 'nearoh81031')


def emit_halcyonscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = 'Console.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, body, 'halcyonscript81031')


def emit_oblock(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Oblock print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, body, 'oblock81031')


def emit_tegolang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tego println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = 'main = do println "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, body, 'tegolang81031')


SPECS = {
    'gossamer81031': (
        'gossamer',
        'Statically typed language with forward pipes |>, closures, cohort/spawn, Result / CPython WASI',
        'https://github.com/gossamer-lang/gossamer',
        emit_gossamer,
        [
            (
                'fn double(x: i64) -> i64 { x * 2 }\n'
                'fn add(a: i64, b: i64) -> i64 { a + b }\n'
                'let result = 3 |> double |> |v| add(10, v)\n'
                'println(f"answer: {result}")\n',
                'answer: 16\n',
            ),
            (
                'use std::errors\n'
                'fn fetch(name: String) -> Result<String, errors::Error> { Ok(name) }\n'
                'fn gather() -> Result<(), errors::Error> {\n'
                '    cohort {\n'
                '        let a = spawn(|| fetch("one"))\n'
                '        let b = spawn(|| fetch("two"))\n'
                '        println("{} {}", a.join()??, b.join()??)\n'
                '    }\n'
                '}\n'
                'fn main() {\n'
                '    println("{:?}", gather())\n'
                '}\n',
                'one two\nOk(())\n',
            ),
            (
                'fn fact(n: i64) -> i64 {\n'
                '    if n <= 1 { return 1 }\n'
                '    return n * fact(n - 1)\n'
                '}\n'
                'fn main() {\n'
                '    let mut s = 0\n'
                '    for x in [1, 2, 3, 4] { s = s + x }\n'
                '    println("{} {}", fact(5), s)\n'
                '}\n',
                '120 10\n',
            ),
        ],
        [
            'fn main() { println(undefined_var) }\n',
            'fn main() { let x = 1 / 0 }\n',
            'fn main() { println("unterminated)\n',
        ],
    ),
    'fusionjava81031': (
        'fusion-java',
        'Ion Fusion Racket/Scheme dialect over Amazon Ion S-expressions and structs / CPython WASI',
        'https://github.com/ion-fusion/fusion-java',
        emit_fusionjava,
        [
            (
                '(for [(value [{marketplace_id: "US"}, {marketplace_id: "JP"}])]\n'
                '  (writeln (. value "marketplace_id")))\n',
                'US\nJP\n',
            ),
            (
                '(define (fact n)\n'
                '  (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(let ([a (fact 6)] [b (+ 10 20 3)])\n'
                '  (writeln a " " b))\n',
                '720 33\n',
            ),
            (
                '(define make_adder (lambda (k) (lambda (x) (+ x k))))\n'
                '(define add9 (make_adder 9))\n'
                '(display (string_append "res=" (add9 33)))\n',
                'res=42',
            ),
        ],
        [
            '(display 1',
            '(unknown_symbol 123)',
            '(/ 10 0)',
        ],
    ),
    'nili81031': (
        'nili',
        'Memory-safe statically typed language with &mut refs, Result/?, and undo blocks / CPython WASI',
        'https://github.com/nili-lang/nili',
        emit_nili,
        [
            (
                'struct Account { owner: String, balance: int }\n'
                'func take(from: &mut Account, amount: int) -> Result[int, String] {\n'
                '    if from.balance < amount { return Err(f"{from.owner} is short"); }\n'
                '    from.balance -= amount;\n'
                '    return Ok(amount);\n'
                '}\n'
                'func send(from: &mut Account, to: &mut Account, amount: int) -> Result[int, String] {\n'
                '    undo {\n'
                '        to.balance += amount;\n'
                '        take(from, amount)?;\n'
                '    }\n'
                '    return Ok(amount);\n'
                '}\n'
                'func main() {\n'
                '    mut ada = Account { owner: String.from("ada"), balance: 100 };\n'
                '    mut linus = Account { owner: String.from("linus"), balance: 5 };\n'
                '    print(send(&mut linus, &mut ada, 50));\n'
                '    print(ada.balance, linus.balance);\n'
                '}\n',
                'Err("linus is short")\n100 5\n',
            ),
            (
                'func fib(n: int) -> int {\n'
                '    if n <= 1 { return n; }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'func main() {\n'
                '    mut i = 0;\n'
                '    mut acc = 0;\n'
                '    while i < 5 {\n'
                '        acc += fib(i);\n'
                '        i += 1;\n'
                '    }\n'
                '    print(acc, fib(7));\n'
                '}\n',
                '7 13\n',
            ),
            (
                'struct Box { v: int }\n'
                'func bump(b: &mut Box, d: int) { b.v += d; }\n'
                'func main() {\n'
                '    mut b = Box { v: 11 };\n'
                '    bump(&mut b, 31);\n'
                '    print(b.v);\n'
                '}\n',
                '42\n',
            ),
        ],
        [
            'func main() { print(missing_var); }\n',
            'func main() { mut x = 5 / 0; }\n',
            'func main() { mut x = 1\n',
        ],
    ),
    'gl81031': (
        'gl',
        'GLanguage scripting language with Vec, Tuple, HashMap, closures, and implicit return / CPython WASI',
        'https://github.com/Skalamark/gl',
        emit_gl,
        [
            (
                'let add_three = fn(x) { x + 3 }\n'
                'let call_two_times = fn(x, f) { f(f(x)) }\n'
                'call_two_times(3, add_three)\n',
                '9\n',
            ),
            (
                'let hashmap = {\n'
                '  "name": "GL",\n'
                '  true: "yes",\n'
                '  42: "answer",\n'
                '}\n'
                'hashmap["na" + "me"] + ":" + hashmap[42] + ":" + hashmap[!false]\n',
                'GL:answer:yes\n',
            ),
            (
                'let vec = [1, true, fn(x) { x * 7 }]\n'
                'vec[1 + 1](6) + (2 + (3 * 4) - (10 / 5))\n',
                '54\n',
            ),
        ],
        [
            'unknown_ident + 1\n',
            '10 / 0\n',
            'let x = [1, 2\n',
        ],
    ),
    'nearoh81031': (
        'Nearoh-Coding-Language',
        'Python-inspired imperative and OOP language with classes, closures, lists, dicts / CPython WASI',
        'https://github.com/ReeceGilbert/Nearoh-Coding-Language',
        emit_nearoh,
        [
            (
                'class Vector2():\n'
                '    def __init__(self, x, y):\n'
                '        self.x = x\n'
                '        self.y = y\n'
                'points = [Vector2(1, 2), Vector2(3, 4)]\n'
                'for p in points:\n'
                '    print(p.x + p.y)\n'
                'items = [10, 20, 30]\n'
                'items[1] = 99\n'
                'items[3] = 44\n'
                'print(items, len("Nearoh"))\n',
                '3\n7\n[10, 99, 30, 44] 6\n',
            ),
            (
                'def outer(base):\n'
                '    def inner(delta):\n'
                '        return base + delta\n'
                '    return inner\n'
                'f = outer(40)\n'
                'print(f(2))\n',
                '42\n',
            ),
            (
                'stats = {\n'
                '    "runs": 1,\n'
                '    "language": "Nearoh"\n'
                '}\n'
                'stats["runs"] = stats["runs"] + 4\n'
                'print(has(stats, "runs"), stats["runs"])\n',
                'True 5\n',
            ),
        ],
        [
            'print(missing_name)\n',
            'a = [1, 2]\nprint(a[5])\n',
            'if True:\nprint(1)\n',
        ],
    ),
    'halcyonscript81031': (
        'HalcyonScript',
        'Imperative scripting language with var/const/global, for-from-to-step, func, Console API / CPython WASI',
        'https://github.com/Nicetink/HalcyonScript',
        emit_halcyonscript,
        [
            (
                'var sum = 0\n'
                'for i from 0 to 10 step 2 {\n'
                '    sum = sum + i\n'
                '}\n'
                'Console.writeln("sum=" + sum)\n',
                'sum=30\n',
            ),
            (
                'const SCALE = 3\n'
                'func calc(a, b) {\n'
                '    return (a + b) * SCALE\n'
                '}\n'
                'var r = calc(5, 9)\n'
                'if r > 40 {\n'
                '    print r\n'
                '} else {\n'
                '    print 0\n'
                '}\n',
                '42\n',
            ),
            (
                'var csv = "apple,banana,orange"\n'
                'var fruits = String.split(csv, ",")\n'
                'Console.write(fruits[1])\n',
                'banana',
            ),
        ],
        [
            'const K = 1\nK = 2\n',
            'var x = 10 / 0\n',
            'func bad( { return 1 }\n',
        ],
    ),
    'oblock81031': (
        'Oblock',
        'Prototype-based OOP and FP language unifying object blocks, list blocks, and arrow lambdas / CPython WASI',
        'https://github.com/Dantevg/Oblock',
        emit_oblock,
        [
            (
                'a = {\n'
                '    x = 21\n'
                '    y = 2*x\n'
                '}\n'
                'b = [16, x = 42, (if true: -x), 32]\n'
                'print(a.y, b.1, b.x, b.2)\n',
                '42, 16, 42, -42\n',
            ),
            (
                'Vector = {\n'
                '    "+" that => this.clone {\n'
                '        x = this.x + that.x\n'
                '        y = this.y + that.y\n'
                '    }\n'
                '}\n'
                'v = Vector.clone {\n'
                '    x = 10\n'
                '    y = 20\n'
                '}\n'
                'print(v + v)\n',
                '{ x = 20; y = 40 }\n',
            ),
            (
                'map = fn => list => {\n'
                '    new = []\n'
                '    for x in list: new.append(fn x)\n'
                '    return new\n'
                '}\n'
                'l = map (x => x+1) [10, 20, 30]\n'
                'print l\n',
                '[11, 21, 31]\n',
            ),
        ],
        [
            'x = 1\nx := 2\n',
            'print(missing_sym)\n',
            'a = { x = 1\n',
        ],
    ),
    'tegolang81031': (
        'tego-lang',
        'Dynamically typed functional language with pattern matching, curried fns, and do IO / CPython WASI',
        'https://github.com/pixilcode/tego-lang',
        emit_tegolang,
        [
            (
                'factorial n =\n'
                '  match n to\n'
                '  | 0 -> 1\n'
                '  | _ -> n * factorial (n - 1)\n'
                'main = do\n'
                '  println (factorial 6)\n',
                '720\n',
            ),
            (
                'fib n =\n'
                '  match n to\n'
                '  | 0 -> 0\n'
                '  | 1 -> 1\n'
                '  | _ -> fib (n - 1) + fib (n - 2)\n'
                'classify p =\n'
                '  match p to\n'
                '  | (1, x) -> x + 10\n'
                '  | _ -> 0\n'
                'main = do\n'
                '  println (fib 8)\n'
                '  println (classify (1, 32))\n',
                '21\n42\n',
            ),
            (
                'apply2 f x = f (f x)\n'
                'inc = fn a -> a + 1\n'
                'main = if (apply2 inc 40) == 42 then "ok" else "no"\n',
                'ok\n',
            ),
        ],
        [
            'main = match 5 to | 1 -> "one"\n',
            'main = 1 / 0\n',
            'main = if true then 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81031a.py', k], tests, ref)
