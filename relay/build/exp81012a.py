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


def _escape_c_str(s):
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
        elif ch == '\0':
            out.append('\\0')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_tsugi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tsugi say() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    parts = []
    left_lines = left.split('\n')
    right_lines = right.split('\n')
    for line in left_lines[:-1]:
        parts.append('say("' + _escape_c_str(line) + '")\n')
    mid = _escape_c_str(left_lines[-1]) + D + _escape_c_str(right_lines[0])
    parts.append('say("' + mid + '")\n')
    for line in right_lines[1:]:
        parts.append('say("' + _escape_c_str(line) + '")\n')
    return _make_source(raw, ''.join(parts), 'tsugi81012')


def emit_exin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = 'print -raw "' + _escape_c_str(left) + D + _escape_c_str(right) + '"\n'
    return _make_source(raw, text, 'exin81012')


def emit_fajar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('fajar-lang println() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    parts = ['fn main() {\n']
    left_lines = left.split('\n')
    right_lines = right.split('\n')
    for line in left_lines[:-1]:
        parts.append('    println("' + _escape_c_str(line) + '")\n')
    mid = _escape_c_str(left_lines[-1]) + D + _escape_c_str(right_lines[0])
    parts.append('    println("' + mid + '")\n')
    for line in right_lines[1:]:
        parts.append('    println("' + _escape_c_str(line) + '")\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'fajar81012')


def emit_toylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = 'output("' + _escape_c_str(left) + D + _escape_c_str(right) + '");\n'
    return _make_source(raw, text, 'toylang81012')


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
    'tsugi81012': emit_tsugi,
    'exin81012': emit_exin,
    'fajar81012': emit_fajar,
    'toylang81012': emit_toylang,
}

# ---- Positive controls ----

_TSUGI_FIZZBUZZ = (
    'let fizzbuzz(n:I64):Text {\n'
    '  var fb = ""\n'
    '  if n % 3 == 0 { fb = fb ++ "fizz" }\n'
    '  if n % 5 == 0 { fb ++= "buzz" }\n'
    '  fb.count != 0 ? fb : n.toText()\n'
    '}\n'
    'for s in (1...15).map(fizzbuzz) { say(s) }\n'
)
_TSUGI_FIZZBUZZ_OUT = (
    '1\n2\nfizz\n4\nbuzz\nfizz\n7\n8\nfizz\nbuzz\n11\nfizz\n13\n14\nfizzbuzz\n'
)

_TSUGI_FIB = (
    'let fib(n:I64):I64 {\n'
    '  if n <= 1 { return n }\n'
    '  fib(n - 1) + fib(n - 2)\n'
    '}\n'
    'say(fib(10))\n'
)

_TSUGI_MUT = (
    'var acc:Text = "a"\n'
    'var i:I64 = 1\n'
    'while i <= 4 {\n'
    '  acc ++= ":" ++ (i * i).toText()\n'
    '  i += 1\n'
    '}\n'
    'say(acc)\n'
)

_EXIN_REVERSE = (
    '# Reverse string s\n'
    'def reverse(s)\n'
    '    str new\n'
    '    int index = s.len\n'
    '    while index\n'
    '        index -= 1\n'
    '        new += s[index]\n'
    '    return new\n'
    'str s2, s1 = "abracadabra"\n'
    's2 = reverse(s1)\n'
    'print -raw s1, " reversed is ", s2, 2 * "\\n"\n'
)

_EXIN_DOWHILE = (
    'int n = 1, prod = 1\n'
    'do\n'
    '    prod *= n\n'
    '    n += 1\n'
    '    if n > 5\n'
    '        break\n'
    'while 1\n'
    'print "fact", prod\n'
)

_EXIN_REPEAT = (
    'str tag = "xy"\n'
    'int k = 3\n'
    'print k * tag\n'
)

_FAJAR_FIB = (
    'fn fibonacci(n: i64) -> i64 {\n'
    '    if n <= 1 { n }\n'
    '    else { fibonacci(n - 1) + fibonacci(n - 2) }\n'
    '}\n'
    'fn main() {\n'
    '    let res = fibonacci(10)\n'
    '    println(f"fib(10)={res}")\n'
    '}\n'
)

_FAJAR_PIPE = (
    'fn double(x: i64) -> i64 { x * 2 }\n'
    'fn add_one(x: i64) -> i64 { x + 1 }\n'
    'fn main() {\n'
    '    let mut total = 0\n'
    '    for i in 1..=4 {\n'
    '        total += i\n'
    '    }\n'
    '    let out = total |> double |> add_one\n'
    '    let label = match out {\n'
    '        21 => "twenty-one",\n'
    '        _ => "other"\n'
    '    }\n'
    '    println(label)\n'
    '}\n'
)

_FAJAR_CTX = (
    '@kernel fn sensor_val(x: i64) -> i64 { x * 3 + 5 }\n'
    '@safe fn main() {\n'
    '    let f = fn(y: i64) -> i64 { y + 10 }\n'
    '    println(f(sensor_val(4)))\n'
    '}\n'
)

_TOY_CLASS = (
    'class Person {\n'
    '    func Person(name, age) {\n'
    '        this.name = name;\n'
    '        this.age = age;\n'
    '    }\n'
    '    func display() {\n'
    '        output("Name: " + this.name + "\\n");\n'
    '        output("Age: " + this.age + "\\n");\n'
    '    }\n'
    '}\n'
    'class Student inherit Person {\n'
    '    func Student(name, age, marks) {\n'
    '        super(name, age);\n'
    '        this.marks = marks;\n'
    '    }\n'
    '    func display() {\n'
    '        output("Name: " + this.name + "\\n");\n'
    '        output("Age: " + this.age + "\\n");\n'
    '        output("Marks: " + this.marks + "\\n");\n'
    '    }\n'
    '}\n'
    'var s = Student("Spongebob", 79, 99.98);\n'
    's.display();\n'
)

_TOY_LOOPS = (
    'func add(a, b) { return a + b; }\n'
    'var sum = 0;\n'
    'var c = 1;\n'
    'loop 4 {\n'
    '    sum = add(sum, c);\n'
    '    c += 1;\n'
    '}\n'
    'loop i in [10, 20, 30] {\n'
    '    if i > 15 {\n'
    '        sum += i;\n'
    '    }\n'
    '}\n'
    'var k = 0;\n'
    'loop if k < 2 {\n'
    '    sum += 1;\n'
    '    k += 1;\n'
    '}\n'
    'output(string(sum) + "\\n");\n'
)

_TOY_MAP = (
    'var m = { lang: "ToyLang", ver: 1 };\n'
    'var n = number("42");\n'
    'output(m.lang + ":" + type(m) + ":" + string(n + m.ver) + "\\n");\n'
)

SPECS = {
    'tsugi81012': (
        'tsugi',
        'Statically typed, garbage-collected Wasm language with range/map and say() / CPython WASI',
        'https://github.com/dankogai/tsugi',
        [
            (_TSUGI_FIZZBUZZ, _TSUGI_FIZZBUZZ_OUT),
            (_TSUGI_FIB, '55\n'),
            (_TSUGI_MUT, 'a:1:4:9:16\n'),
            (
                emit_tsugi('a"b\\c\td\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\td\nZ\n',
            ),
        ],
        [
            'let x = 1\nx = 2\n',
            'say(1 + "bad")\n',
            'say(unclosed\n',
        ],
    ),
    'exin81012': (
        'EXIN-The-Experimental-Interpreter',
        'Indentation-based imperative scripting language with str/int types and print -raw / CPython WASI',
        'https://github.com/erikdelange/EXIN-The-Experimental-Interpreter',
        [
            (_EXIN_REVERSE, 'abracadabra reversed is arbadacarba\n\n'),
            (_EXIN_DOWHILE, 'fact 120\n'),
            (_EXIN_REPEAT, 'xyxyxy\n'),
            (
                emit_exin('a"b\\c\td\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\td\nZ\n',
            ),
        ],
        [
            'int x = "oops"\n',
            'print unknown_var\n',
            'if 1\nprint 2\n',
        ],
    ),
    'fajar81012': (
        'fajar-lang',
        'Context-isolated (@kernel/@safe) systems language with pipelines, match, and f-strings / CPython WASI',
        'https://github.com/fajarkraton/fajar-lang',
        [
            (_FAJAR_FIB, 'fib(10)=55\n'),
            (_FAJAR_PIPE, 'twenty-one\n'),
            (_FAJAR_CTX, '27\n'),
            (
                emit_fajar('a"b\\c\td\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\td\nZ\n',
            ),
        ],
        [
            'fn helper() { println("no main") }\n',
            'fn main() { let x = 1\n x = 2 }\n',
            '@bogus fn main() { println("bad") }\n',
        ],
    ),
    'toylang81012': (
        'toylang-prototype',
        'Dynamically typed language with classes/inheritance, 3 loop forms, hashmaps, and output() / CPython WASI',
        'https://github.com/asifali411/toylang-prototype',
        [
            (_TOY_CLASS, 'Name: Spongebob\nAge: 79\nMarks: 99.98\n'),
            (_TOY_LOOPS, '62\n'),
            (_TOY_MAP, 'ToyLang:hashmap:43\n'),
            (
                emit_toylang('a"b\\c\td\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\td\nZ\n',
            ),
        ],
        [
            'output(missing_var);\n',
            'var x = 10 / 0;\n',
            'output("missing semicolon")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81012a.py', k], tests, ref)
