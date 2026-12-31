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


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_gm(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'broadcast "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_pra(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_codi(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('{', '\\{')
    er = _escape_c_double(right).replace('{', '\\{')
    prog = 'fn main() uses io {\n    print("' + el + D + er + '")\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_freya(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'PRIVATE FUNCTION main() RETURNS void:\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        'END FUNCTION main\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_kenga(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('${', '\\${')
    er = _escape_c_double(right).replace('${', '\\${')
    prog = 'fn main() -> i64 {\n    print("' + el + D + er + '");\n    return 0;\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_quimera(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'gm82001': [
        'gm-lang',
        'GM crypto-themed language (token/block, stake/burn/yield/swap, mine fns, sus/rekt, grind loops, broadcast) / QuickJS WASI',
    ],
    'pra82001': [
        'MyLangauge',
        'Pra dynamic scripting language (func : params { ... } and -> lambdas, lists, string *, inline if-else, for/to/step, print) / QuickJS WASI',
    ],
    'codi82001': [
        'codi',
        'Codi permission-checked static language (fn/uses permissions, let/var, struct, Map, closures, catch, {expr} interpolation, print) / QuickJS WASI',
    ],
    'freya82001': [
        'freya',
        'Freya statically typed uppercase-keyword language (PRIVATE FUNCTION/RETURNS/END FUNCTION, BIND/SHADOW, EQUAL, ARRAY/AT, print) / QuickJS WASI',
    ],
    'kenga82001': [
        'kenga-lang',
        'Kenga compiled/VM language (fn/let/destructuring, struct/enum/match, bitops, ternary, ${expr} interpolation, print/println) / QuickJS WASI',
    ],
    'quimera82001': [
        'quimera',
        'Quimera statically typed language (Integer/Float/String/Char/Boolean, typed List append/remove/size, If/ElseIf/While/For, Print) / QuickJS WASI',
    ],
}

wrap = {
    'gm82001': emit_gm,
    'pra82001': emit_pra,
    'codi82001': emit_codi,
    'freya82001': emit_freya,
    'kenga82001': emit_kenga,
    'quimera82001': emit_quimera,
}

tests = {
    'gm82001': [
        (
            'block MAX_SUPPLY = 21000000;\n'
            'token a = 5;\n'
            'token b = 10;\n'
            'token sum = a stake b;\n'
            'token diff = b burn a;\n'
            'token prod = a yield b;\n'
            'token quot = b swap a;\n'
            'broadcast "s=" + sum + ",d=" + diff + ",p=" + prod + ",q=" + quot + ",m=" + MAX_SUPPLY;\n',
            's=15,d=5,p=50,q=2,m=21000000',
        ),
        (
            'mine calculate_gas(amount, rate) {\n'
            '    return amount yield rate;\n'
            '}\n'
            'token balance = 120;\n'
            'token fee = calculate_gas(10, 5);\n'
            'sus (balance burn fee > 50) {\n'
            '    broadcast "whale:" + (balance burn fee);\n'
            '} rekt {\n'
            '    broadcast "rekt";\n'
            '}\n',
            'whale:70',
        ),
        (
            'mine fib(n) {\n'
            '    sus (n <= 1) { return n; }\n'
            '    return fib(n burn 1) stake fib(n burn 2);\n'
            '}\n'
            'token i = 0;\n'
            'token acc = 0;\n'
            'grind (i < 5) {\n'
            '    acc = acc stake fib(i stake 1);\n'
            '    i = i stake 1;\n'
            '}\n'
            'broadcast "acc=" + acc + "\\n";\n',
            'acc=12\n',
        ),
    ],
    'pra82001': [
        (
            'x = (3 + 2) * 4 - 2 ^ 3\n'
            's = "hi " * 3 + "pra"\n'
            'xs = [1] + [2, 3]\n'
            'print(s + ":" + xs[2] + ":" + len(xs) + ":" + x)\n',
            'hi hi hi pra:3:3:12',
        ),
        (
            'func add : a, b -> a + b\n'
            'double = func : n -> n * 2\n'
            'tot = 0\n'
            'for i = 1 to 10 step 2 {\n'
            '    if i == 7\n'
            '        continue\n'
            '    tot = add(tot, double(i))\n'
            '}\n'
            'flag = 10 if tot > 30 else 11\n'
            'print(tot + ":" + flag)\n',
            '36:10',
        ),
        (
            'func fact : n {\n'
            '    if n <= 1 {\n'
            '        return 1\n'
            '    }\n'
            '    return n * fact(n - 1)\n'
            '}\n'
            'v = num("42") + fact(5)\n'
            'print("v=" + v + "\\n")\n',
            'v=162\n',
        ),
    ],
    'codi82001': [
        (
            'fn load(path: Text) -> Text! uses fs.read = fail("missing:" + path)\n'
            'fn main() -> ! uses io, fs.read {\n'
            '    let notes = load("notes.txt") catch problem {\n'
            '        print("empty=" + problem + ";")\n'
            '        "abc"\n'
            '    }\n'
            '    print("{notes.len} bytes")\n'
            '}\n',
            'empty=missing:notes.txt;3 bytes',
        ),
        (
            'struct Person { name: Text, age: Int }\n'
            'fn main() uses io {\n'
            '    var ages: Map[Text, Int] = Map.new()\n'
            '    ages.set("Ada", 36)\n'
            '    let xs = [Person { name: "Bob", age: 40 }, Person { name: "Ada", age: 36 }]\n'
            '    let ordered = xs.sorted_by(fn(a, b) = a.age < b.age)\n'
            '    print("{ages.get("Ada").otherwise(0)}:{ages.get("Eve").otherwise(9)}:{ordered[0].name}")\n'
            '}\n',
            '36:9:Ada',
        ),
        (
            'fn fib(n: Int) -> Int {\n'
            '    if n <= 1 { return n }\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'fn main() uses io {\n'
            '    var s = 0\n'
            '    for x in [2, 3, 5] {\n'
            '        s += fib(x)\n'
            '    }\n'
            '    print("sum={s}\\n")\n'
            '}\n',
            'sum=8\n',
        ),
    ],
    'freya82001': [
        (
            'PRIVATE FUNCTION greet(name: string) RETURNS void:\n'
            '    print("hello, " + name)\n'
            'END FUNCTION greet\n'
            'PRIVATE FUNCTION main() RETURNS void:\n'
            '    greet("freya")\n'
            'END FUNCTION main\n',
            'hello, freya',
        ),
        (
            'PRIVATE FUNCTION sum_arr(arr: array OF int) RETURNS int:\n'
            '    BIND i: int TO 0\n'
            '    BIND acc: int TO 0\n'
            '    WHILE i LESS THAN len(arr) DO\n'
            '        BIND acc TO acc + (arr AT i)\n'
            '        BIND i TO i + 1\n'
            '    END WHILE\n'
            '    RETURN acc\n'
            'END FUNCTION sum_arr\n'
            'PRIVATE FUNCTION main() RETURNS void:\n'
            '    BIND xs TO ARRAY 4, 7, 9 OF int END\n'
            '    BIND total TO sum_arr(xs)\n'
            '    IF total EQUAL 20 THEN\n'
            '        SHADOW total: int TO total * 2\n'
            '        print("ok:" + int_to_string(total))\n'
            '    ELSE\n'
            '        print("bad")\n'
            '    END IF\n'
            'END FUNCTION main\n',
            'ok:40',
        ),
        (
            'PRIVATE FUNCTION fact(n: int) RETURNS int:\n'
            '    IF n LESS THAN 2 THEN\n'
            '        RETURN 1\n'
            '    END IF\n'
            '    RETURN n * fact(n - 1)\n'
            'END FUNCTION fact\n'
            'PRIVATE FUNCTION main() RETURNS void:\n'
            '    print("f6=" + int_to_string(fact(6)) + "\\n")\n'
            'END FUNCTION main\n',
            'f6=720\n',
        ),
    ],
    'kenga82001': [
        (
            'enum Msg { Ping, Val(i64) }\n'
            'fn eval_msg(m: Msg) -> i64 {\n'
            '    return match m {\n'
            '        Ping => 10,\n'
            '        Val(x) => x * 3,\n'
            '    };\n'
            '}\n'
            'fn main() -> i64 {\n'
            '    let (a, b) = (0x10, 0b101);\n'
            '    let c = (a & b) | (1 << 2);\n'
            '    let ok = c > 2 ? "yes" : "no";\n'
            '    print("m=${eval_msg(Val(7))},c=${c},ok=${ok}");\n'
            '    return 0;\n'
            '}\n',
            'm=21,c=4,ok=yes',
        ),
        (
            'struct Box { w: i64, h: i64 }\n'
            'fn main() -> i64 {\n'
            '    let bx = Box { w: 3, h: 4 };\n'
            '    let m = map_new();\n'
            '    map_set(m, "area", bx.w * bx.h);\n'
            '    let s = 0;\n'
            '    for i in 1..10 step 2 {\n'
            '        if i == 5 { continue; }\n'
            '        s += i;\n'
            '    }\n'
            '    print("a=" + to_str(map_get(m, "area")) + ",s=" + to_str(s));\n'
            '    return 0;\n'
            '}\n',
            'a=12,s=20',
        ),
        (
            'fn main() -> i64 {\n'
            '    let parts = split("alpha,beta,gamma", ",");\n'
            '    println("${parts[1]}:${len(parts)}");\n'
            '    return 0;\n'
            '}\n',
            'beta:3\n',
        ),
    ],
    'quimera82001': [
        (
            'Integer factorial(Integer n)\n'
            '    If (n <= 1)\n'
            '        Return 1;\n'
            '    End\n'
            '    Return n * factorial(n - 1);\n'
            'End\n'
            'Integer List numeros {3, 5, 6};\n'
            'numeros.append(4);\n'
            'Integer sum = 0;\n'
            'For (Integer i = 0 : i < numeros.size() : i += 1)\n'
            '    sum += factorial(numeros[i]);\n'
            'End\n'
            'Print("sum=" + sum);\n',
            'sum=870',
        ),
        (
            'Integer a[3];\n'
            'a[0] = 10;\n'
            'a[1] = 20;\n'
            'a[2] = 30;\n'
            'Integer List xs {10, 20, 30};\n'
            'xs.remove(1);\n'
            'If (xs.size() == 2 && a[1] == 20)\n'
            '    Print("ok", xs[1]);\n'
            'Else\n'
            '    Print("fail");\n'
            'End\n',
            'ok 30',
        ),
        (
            'Integer k = 1;\n'
            'Integer acc = 0;\n'
            'While (k <= 5)\n'
            '    acc += k * k;\n'
            '    k += 1;\n'
            'End\n'
            'Println("sq=" + acc);\n',
            'sq=55\n',
        ),
    ],
}

bad = {
    'gm82001': 'block MAX_SUPPLY = 21000000;\nMAX_SUPPLY = 1;\n',
    'pra82001': 'x = [1, 2] + 3\n',
    'codi82001': 'fn main() {\n    print("denied")\n}\n',
    'freya82001': 'PRIVATE FUNCTION main() RETURNS void:\n    print("num=" + 42)\nEND FUNCTION main\n',
    'kenga82001': 'fn main() -> i64 {\n    let m = 1;\n    match m { 0 => println("zero") }\n    return 0;\n}\n',
    'quimera82001': 'Integer x = "no es entero";\n',
}


def register(reg):
    reg(
        'gm82001',
        'qjs',
        ['--std', '--script', '/tools/exp82001a_gm82001.js'],
        tests['gm82001'],
        'https://github.com/tusharpamnani/gm-lang',
    )
    reg(
        'pra82001',
        'qjs',
        ['--std', '--script', '/tools/exp82001a_pra82001.js'],
        tests['pra82001'],
        'https://github.com/Heracol/MyLangauge',
    )
    reg(
        'codi82001',
        'qjs',
        ['--std', '--script', '/tools/exp82001a_codi82001.js'],
        tests['codi82001'],
        'https://github.com/GoreeCloud/codi',
    )
    reg(
        'freya82001',
        'qjs',
        ['--std', '--script', '/tools/exp82001a_freya82001.js'],
        tests['freya82001'],
        'https://github.com/Reim-developer/freya',
    )
    reg(
        'kenga82001',
        'qjs',
        ['--std', '--script', '/tools/exp82001a_kenga82001.js'],
        tests['kenga82001'],
        'https://github.com/GermannM3/kenga-lang',
    )
    reg(
        'quimera82001',
        'qjs',
        ['--std', '--script', '/tools/exp82001a_quimera82001.js'],
        tests['quimera82001'],
        'https://github.com/Allan2612/quimera',
    )
