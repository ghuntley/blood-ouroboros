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
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def emit_yona(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'import print from Std\\Io in print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'yona81059')


def emit_madlib(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Madlib IO.putLine wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'import IO from "IO"\nIO.putLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'madlib81059')


def emit_grotsky(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Grotsky io.println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'io.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'grotsky81059')


def emit_binarian(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Binarian print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'binarian81059')


def emit_miniuni(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('miniUni print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'miniuni81059')


def emit_hp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('HP Chap wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Chap "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'hp81059')


def emit_mila(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MiLa println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'mila81059')


wrap = {
    'yona81059': emit_yona,
    'madlib81059': emit_madlib,
    'grotsky81059': emit_grotsky,
    'binarian81059': emit_binarian,
    'miniuni81059': emit_miniuni,
    'hp81059': emit_hp,
    'mila81059': emit_mila,
}


# ---- Yona controls ----
_YONA_FIB = (
    "-- Recursive Fibonacci\n"
    "let fib n = if n <= 1 then n else fib (n - 1) + fib (n - 2)\n"
    "in fib 10\n"
)
_YONA_ADT = (
    "type Option a = Some a | None\n"
    "let map fn opt =\n"
    "    case opt of\n"
    "        Some x -> Some (fn x)\n"
    "        None -> None\n"
    "    end\n"
    "in case map (\\x -> x * 2) (Some 21) of\n"
    "    Some v -> v\n"
    "    None -> 0\n"
    "end\n"
)
_YONA_COMP = (
    "import println from Std\\Io in\n"
    "let foldl fn acc seq =\n"
    "    case seq of\n"
    "        [] -> acc\n"
    "        [h|t] -> foldl fn (fn acc h) t\n"
    "    end,\n"
    "    nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],\n"
    "    doubled = [x * 2 for x = nums],\n"
    "    big = [x for x = doubled, if x > 10]\n"
    "in println (foldl (\\a b -> a + b) 0 big)\n"
)

# ---- Madlib controls ----
_MADLIB_CURRY = (
    'import IO from "IO"\n'
    "add :: Integer -> Integer -> Integer\n"
    "add = (a, b) => a + b\n"
    "addFive = add(5)\n"
    "IO.putLine(17 |> addFive)\n"
)
_MADLIB_ADT = (
    'import IO from "IO"\n'
    "type User = LoggedIn(String) | Anonymous\n"
    "userDisplayName = where {\n"
    "  LoggedIn(name) => name,\n"
    '  Anonymous => "Anonymous"\n'
    "}\n"
    "pos = { x: 3, y: 7, z: -1 }\n"
    "upd = { ...pos, z: 1 }\n"
    'u = LoggedIn("Ada")\n'
    'IO.putLine(userDisplayName(u) + ":" + (upd.z == 1 ? "ok" : "no"))\n'
)
_MADLIB_REC = (
    'import IO from "IO"\n'
    "import List from 'List'\n"
    "fact = (n) => if (n <= 1) { 1 } else { n * fact(n - 1) }\n"
    "xs = List.map((x) => x * 2, [1, 2, 3])\n"
    "IO.putLine(fact(5) + xs[0] - xs[0])\n"
)
# Oops: Madlib spec doesn't show list subscript xs[0]; let's use List.reduce instead of xs[0]!
_MADLIB_REC = (
    'import IO from "IO"\n'
    "import List from 'List'\n"
    "fact = (n) => if (n <= 1) { 1 } else { n * fact(n - 1) }\n"
    "xs = List.map((x) => x * 2, [1, 2, 3])\n"
    "total = List.reduce((a, b) => a + b, 0, xs)\n"
    "IO.putLine(fact(5) + total)\n"
)

# ---- Grotsky controls ----
_GROTSKY_CLOSURE = (
    "fn makeCounter() {\n"
    "    let n = 0\n"
    "    fn wrap() {\n"
    "        n = n + 1\n"
    "        return n\n"
    "    }\n"
    "    return wrap\n"
    "}\n"
    "let c = makeCounter()\n"
    "io.println(c(), c(), c(), 2^4)\n"
)
_GROTSKY_CLASS = (
    "class Base {\n"
    "    init(v) { this.v = v }\n"
    "    add(other) { return Base(this.v + other.v) }\n"
    "}\n"
    "class Child < Base {\n"
    "    init(v) { super.init(v * 2) }\n"
    "    show() { io.println(this.v) }\n"
    "}\n"
    "let b = Child(5)\n"
    "let c = b + Base(7)\n"
    "io.println(c.v)\n"
)
_GROTSKY_LOOP = (
    "let out = []\n"
    "for let i = 0; i < 6; i = i + 1 {\n"
    "    if i == 2 { continue }\n"
    "    if i == 5 { break }\n"
    "    out = out + [i]\n"
    "}\n"
    "try {\n"
    "    let bad = 1 / 0\n"
    "} catch err {\n"
    "    io.println(out, strings.toUpper(\"ok\"))\n"
    "}\n"
)

# ---- Binarian controls ----
_BINARIAN_FUNC = (
    "// Factorial via while loop and function\n"
    "func fact : n {\n"
    "  var acc = 1\n"
    "  while (> n 1) {\n"
    "    var acc = (* acc n)\n"
    "    var n = (- n 1)\n"
    "  }\n"
    "  return acc\n"
    "}\n"
    "print (fact 5) (+ 0x10 0b101)\n"
)
_BINARIAN_LIST = (
    "var xs = [10 20 30]\n"
    "setindex xs 1 99\n"
    "append xs 40\n"
    "var total = 0\n"
    "for v xs {\n"
    "  if (== v 99) {\n"
    "    continue\n"
    "  }\n"
    "  var total = (+ total v)\n"
    "}\n"
    "print total (index xs 1)\n"
)
_BINARIAN_LOGIC = (
    "var a = 1\n"
    "var b = 0\n"
    "if (and a (not b)) {\n"
    '  print (+ "ok-" (convert 42 str))\n'
    "} else {\n"
    '  print "fail"\n'
    "}\n"
)

# ---- miniUni controls ----
_MINIUNI_PIPE = (
    "inc := fn x -> x + 1\n"
    "dbl := fn x do x * 2\n"
    "res := 5 |> inc |> dbl\n"
    "print res\n"
)
_MINIUNI_MATCH = (
    "p := (10, 20)\n"
    "ok := p is (a, b)\n"
    "mut sum := 0\n"
    "for x in [1, 2, 3, 4] {\n"
    "  sum += x\n"
    "}\n"
    "lbl := switch ok {\n"
    '  true -> "yes",\n'
    '  _ -> "no"\n'
    "}\n"
    'print (lbl + ":" + (if sum == 10 -> "10" else -> "0"))\n'
)
_MINIUNI_EFFECT = (
    "rec := (first: 7, second: 9)\n"
    "inject :mul: fn x -> x * rec.first {\n"
    "  v := handle (:mul) rec.second\n"
    "  print v\n"
    "}\n"
)

# ---- HP controls ----
_HP_FACT = (
    "... Recursive function and factorial\n"
    "Tabe factorial(n) f{\n"
    "    Agar n <= 1 {\n"
    "        Bargard 1\n"
    "    } Vagarna {\n"
    "        Bargard n * factorial(n - 1)\n"
    "    }\n"
    "}f\n"
    "Chap factorial(5) + 5!\n"
)
_HP_COLL = (
    'Set nums = [10, 20, 30, 40]\n'
    "nums.add(50)\n"
    "nums.remove(2)\n"
    'Set user = ["name":"Ali";"age":25]\n'
    'Chap user.value("name") + ":" + str(nums.sum())\n'
)
_HP_LOOP = (
    "Set acc = 0\n"
    "Baraye n Az 1 Ta 10 Gam 2 {\n"
    "    Set acc = acc + n\n"
    "}\n"
    "Emtehan {\n"
    "    Set bad = 10 / 0\n"
    "} Khata {\n"
    "    Chap acc + | -5 |\n"
    "} Hamishe {\n"
    '    Chap "done"\n'
    "}\n"
)

# ---- MiLa controls ----
_MILA_FIB = (
    "fn fib(n) {\n"
    "    var a = 1;\n"
    "    var b = 0;\n"
    "    var c = 0;\n"
    "    while (n > 0) {\n"
    "        set c = a + b;\n"
    "        set b = a;\n"
    "        set a = c;\n"
    "        set n -= 1;\n"
    "    }\n"
    "    return b;\n"
    "}\n"
    "println(fib(10));\n"
)
_MILA_FLOW = (
    "const xs = [2, 4, 6, 8];\n"
    "var total = 0;\n"
    "foreach (x in xs) {\n"
    "    if (x == 4) { continue; }\n"
    "    elif (x == 8) { break; }\n"
    "    set total += x;\n"
    "}\n"
    "var maybe = null;\n"
    "println(total, maybe ?? 99, 1 << 4);\n"
)
_MILA_ESC = (
    'println("A\\x42\\N67\\N{68}\\065");\n'
)


SPECS = {
    'yona81059': (
        'yona',
        'Compiled functional language with let..in, lambdas, ADTs, pattern matching, and comprehensions / CPython WASI',
        'https://github.com/yona-lang/yona',
        [
            (_YONA_FIB, '55\n'),
            (_YONA_ADT, '42\n'),
            (_YONA_COMP, '80\n'),
            (emit_yona('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'let x = 1 in unknownVar\n',
            'case 5 of 1 -> 10 end\n',
            '1 / 0\n',
            'if true then 1\n',
        ],
    ),
    'madlib81059': (
        'madlib',
        'Curried functional language with HM annotations, ADTs, where pattern matching, records, and |> / CPython WASI',
        'https://github.com/madlib-lang/madlib',
        [
            (_MADLIB_CURRY, '22\n'),
            (_MADLIB_ADT, 'Ada:ok\n'),
            (_MADLIB_REC, '132\n'),
            (emit_madlib('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'x = 1\nx = 2\n',
            'if (true) { 1 }\n',
            '1 / 0\n',
            'where(5) { 1 => "one" }\n',
        ],
    ),
    'grotsky81059': (
        'grotsky',
        'Register-VM-inspired scripting language with closures, classes/inheritance, magic methods, and loops / CPython WASI',
        'https://github.com/mliezun/grotsky',
        [
            (_GROTSKY_CLOSURE, '1 2 3 16\n'),
            (_GROTSKY_CLASS, '17\n'),
            (_GROTSKY_LOOP, '[0, 1, 3, 4] OK\n'),
            (emit_grotsky('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'io.println(missingVar)\n',
            'let x = 1 / 0\n',
            'if true {\n',
            'x = 10\n',
        ],
    ),
    'binarian81059': (
        'binarian',
        'Prefix-expression imperative language with var/drop, func..:, loops, and space-separated lists / CPython WASI',
        'https://github.com/farkon00/binarian',
        [
            (_BINARIAN_FUNC, '120 21\n'),
            (_BINARIAN_LIST, '80 99\n'),
            (_BINARIAN_LOGIC, 'ok-42\n'),
            (emit_binarian('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'var x = 1\ndrop x\nprint x\n',
            'print (/ 10 0)\n',
            'if 1 {\n',
            'convert 10 unknown_type\n',
        ],
    ),
    'miniuni81059': (
        'miniUni',
        'Expression-oriented scripting language with :=, fn/do/->, |>, switch/is, and inject/handle effects / CPython WASI',
        'https://github.com/gidra5/miniUni',
        [
            (_MINIUNI_PIPE, '12\n'),
            (_MINIUNI_MATCH, 'yes:10\n'),
            (_MINIUNI_EFFECT, '63\n'),
            (emit_miniuni('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'print unknownVar\n',
            'handle (:missing) 1\n',
            '1 / 0\n',
            'switch 3 { 1 -> 10 }\n',
        ],
    ),
    'hp81059': (
        'HP-Programming-language',
        'Finglish scripting language with Set/Chap/Agar/Vagarna/Loop/Baraye/Tabe/Bargard/Emtehan / CPython WASI',
        'https://github.com/HP2000C/HP-Programming-language',
        [
            (_HP_FACT, '240\n'),
            (_HP_COLL, 'Ali:130\n'),
            (_HP_LOOP, '30\ndone\n'),
            (emit_hp('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'Chap unknownVar\n',
            'Set x = 1 / 0\n',
            'Agar Dorost {\n',
            'Set a = [1, 2]\nChap a.get(5)\n',
        ],
    ),
    'mila81059': (
        'mila',
        'C-like embeddable scripting language with var/const/set, fn/return, loops, ?? and MiLa escapes / CPython WASI',
        'https://github.com/RenrenRihitoRayo/mila',
        [
            (_MILA_FIB, '55\n'),
            (_MILA_FLOW, '8 99 16\n'),
            (_MILA_ESC, 'ABCD5\n'),
            (emit_mila('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'const x = 1;\nset x = 2;\n',
            'println(missingVar);\n',
            'var z = 1 / 0;\n',
            'if (true) { println(1);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81059a.py', k], tests, ref)
