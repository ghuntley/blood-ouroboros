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


def _esc_dq(s, escape_hash=False):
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
        elif escape_hash and c == '#':
            out.append('\\#')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _split_raw(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    return raw.split(D)


def emit_wotpp(raw):
    left, right = _split_raw(raw)
    prog = '"' + _esc_dq(left) + D + _esc_dq(right) + '"'
    res = Source(prog)
    res.raw = raw
    return res


def emit_minimalcc(raw):
    left, right = _split_raw(raw)
    prog = (
        'int main() {\n'
        '    prints("' + _esc_dq(left) + D + _esc_dq(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_gofra(raw):
    left, right = _split_raw(raw)
    prog = (
        'include "std"\n\n'
        'func void main\n'
        '    "' + _esc_dq(left) + D + _esc_dq(right) + '" print\n'
        'end\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_virec(raw):
    left, right = _split_raw(raw)
    prog = (
        'extern printf(fmt: char[], s: char[]);\n'
        'printf("%s", "' + _esc_dq(left) + D + _esc_dq(right) + '");\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_mollang(raw):
    left, right = _split_raw(raw)
    prog = 'process.stdout.write("' + _esc_dq(left) + D + _esc_dq(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_ruxen(raw):
    left, right = _split_raw(raw)
    prog = 'print "' + _esc_dq(left, escape_hash=True) + D + _esc_dq(right, escape_hash=True) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'wotpp79024': ['wotpp', 'Wot++ macro string-manipulation language (let, macros, .. concat, #[...] comments) / QuickJS WASI'],
    'minimalcc79024': ['MinimalCC', 'MinimalCC C-subset language (int/char/void, pointers, arrays, while/for/if, prints/printd) / QuickJS WASI'],
    'gofra79024': ['gofra', 'Gofra concatenative stack-based language (RPN, func, var, for..in..do..end, print/println) / QuickJS WASI'],
    'virec79024': ['virec', 'Vire statically-typed language (func..returns, struct, let, extern, if/while/for) / QuickJS WASI'],
    'mollang79024': ['mol-lang', 'Mol expression-based language (let, function, lambdas, :bind, ++, macros, console.log) / QuickJS WASI'],
    'ruxen79024': ['ruxen', 'Ruxen Ruby-syntax ownership language (let/var, def/class/mixin, match, closures, move checks) / QuickJS WASI'],
}

wrap = {
    'wotpp79024': emit_wotpp,
    'minimalcc79024': emit_minimalcc,
    'gofra79024': emit_gofra,
    'virec79024': emit_virec,
    'mollang79024': emit_mollang,
    'ruxen79024': emit_ruxen,
}

tests = {
    'wotpp79024': [
        (
            '#[ Setup some macros. ]\n'
            'let \\n "\\n"\n'
            'let \\n2 "\\n\\n"\n'
            'let #(x) "# " .. x .. \\n2\n'
            'let link(name, url) "[" .. name .. "](" .. url .. ")"\n'
            '#("Hello, World!")\n'
            'link("Wot++", "https://wotpp.org") .. \\n\n',
            '# Hello, World!\n\n[Wot++](https://wotpp.org)\n',
        ),
        (
            'let wrap(pre, body, post) pre .. body .. post\n'
            'let esc "\\"\\\\\\t"\n'
            'wrap("<", esc, ">")\n',
            '<"\\\t>',
        ),
        (
            'let repeat3(s) s .. "-" .. s .. "-" .. s\n'
            'let tag(k, v) k .. "=" .. v\n'
            'repeat3(tag("x", "42"))\n',
            'x=42-x=42-x=42',
        ),
    ],
    'minimalcc79024': [
        (
            'int is_prime(int n) {\n'
            '    int i;\n'
            '    if (n < 2) return 0;\n'
            '    for (i = 2; i * i <= n; i = i + 1) {\n'
            '        if (n % i == 0) return 0;\n'
            '    }\n'
            '    return 1;\n'
            '}\n'
            'int main() {\n'
            '    int k;\n'
            '    for (k = 2; k <= 12; k = k + 1) {\n'
            '        if (is_prime(k)) { printd(k); prints(" "); }\n'
            '    }\n'
            '    return 0;\n'
            '}\n',
            '2 3 5 7 11 ',
        ),
        (
            'void swap(int *a, int *b) {\n'
            '    int t = *a;\n'
            '    *a = *b;\n'
            '    *b = t;\n'
            '}\n'
            'int main() {\n'
            '    int arr[3];\n'
            '    arr[0] = (1 << 4) | 3;\n'
            '    arr[1] = 29 & 15;\n'
            '    arr[2] = ~0;\n'
            '    swap(&arr[0], &arr[1]);\n'
            '    printd(arr[0]); prints(","); printd(arr[1]); prints(","); printd(arr[2]);\n'
            '    return 0;\n'
            '}\n',
            '13,19,-1',
        ),
        (
            'int fact(int n) {\n'
            '    if (n <= 1) return 1;\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'int main() {\n'
            '    int i = 0, sum = 0;\n'
            '    while (i < 6) {\n'
            '        i = i + 1;\n'
            '        if (i == 3) continue;\n'
            '        if (i == 6) break;\n'
            '        sum = sum + i;\n'
            '    }\n'
            '    printd(fact(5)); prints(":"); printd(sum);\n'
            '    return 0;\n'
            '}\n',
            '120:12',
        ),
    ],
    'gofra79024': [
        (
            'include "std"\n'
            'func void main\n'
            '    2 3 + 4 * println\n'
            '    10 dup + 5 - print\n'
            'end\n',
            '20\n15',
        ),
        (
            '#include "std"\n'
            'var xs = ["Hello", " ", "world!", "\\n"]\n'
            'func void main[]\n'
            '    for x in xs do\n'
            '        x ?> print\n'
            '    end\n'
            'end\n',
            'Hello world!\n',
        ),
        (
            'include "std"\n'
            'func void show\n'
            '    1 if "yes" else "no" end print\n'
            'end\n'
            'func void main\n'
            '    show\n'
            '    0 if "A" else "B" end println\n'
            'end\n',
            'yesB\n',
        ),
    ],
    'virec79024': [
        (
            'extern puti(n: int);\n'
            'struct Vector {\n'
            '    float x;\n'
            '    float y;\n'
            '}\n'
            'func sqrt(n: float) returns float {\n'
            '    if (n < 0) { return 0.0; }\n'
            '    let x = n;\n'
            '    let y = 1.0;\n'
            '    let precision = 0.000001;\n'
            '    while ((x - y) > precision) {\n'
            '        x += y;\n'
            '        x /= 2.0;\n'
            '        y = n / x;\n'
            '    }\n'
            '    return x;\n'
            '}\n'
            'let vec: Vector;\n'
            'vec.x = 3.0;\n'
            'vec.y = 4.0;\n'
            'let mag = sqrt(vec.x * vec.x + vec.y * vec.y);\n'
            'puti(mag * 100);\n',
            '500\n',
        ),
        (
            'extern putchar(c: int);\n'
            'for (let i = 0; i < 6; i += 1) {\n'
            '    if (i == 2) { continue; }\n'
            '    else if (i == 5) { break; }\n'
            '    putchar(65 + i);\n'
            '}\n',
            'ABDE',
        ),
        (
            'extern printf(fmt: char[], a: int, b: int);\n'
            'let nums = [10, 20, 30];\n'
            'let ok: bool = (nums[1] == 20 && nums[2] > 25);\n'
            'printf("%d:%d", nums[0] + nums[2], ok as int);\n',
            '40:1',
        ),
    ],
    'mollang79024': [
        (
            'let list = [1, 2, 3, 4];\n'
            'let sumOfSquares = list\n'
            '    :map((n) => n * n)\n'
            '    :reduce((acc, curr) => acc + curr, 0);\n'
            'console.log(sumOfSquares);\n',
            '30\n',
        ),
        (
            'function greet(who) {\n'
            '    let prefix = "Hi, ";\n'
            '    prefix ++ who ++ "!"\n'
            '}\n'
            'let name = "Mol";\n'
            'console.log(`${greet(name)} [${name:length()}]`);\n',
            'Hi, Mol! [3]\n',
        ),
        (
            'function pair(a, b) { { sum: a + b, prod: a * b } }\n'
            'let lifted = > pair(3, 4);\n'
            'let res = < lifted;\n'
            'let ct = <> (10 + 5);\n'
            'process.stdout.write(res.sum ++ ":" ++ res.prod ++ ":" ++ ct);\n',
            '7:12:15',
        ),
    ],
    'ruxen79024': [
        (
            'class Animal\n'
            '  name: String\n'
            '  def init(@name: String) end\n'
            '  def speak -> String; "..."; end\n'
            'end\n'
            'class Dog < Animal\n'
            '  def speak -> String; "Woof! I am #{self.name}"; end\n'
            'end\n'
            'let d = Dog.new("Rex")\n'
            'puts d.speak\n',
            'Woof! I am Rex\n',
        ),
        (
            'let nums = [1, 2, 3, 4, 5]\n'
            'let evens = nums.filter { |n| n % 2 == 0 }\n'
            'var total = 0\n'
            'evens.each do |n|\n'
            '  total += n\n'
            'end\n'
            'let add = { |a: Int, b: Int| a + b }\n'
            'print "#{total}:#{add.(3, 4)}"\n',
            '6:7',
        ),
        (
            'def classify(x: Int) -> String\n'
            '  match x\n'
            '    0 -> "zero"\n'
            '    1 -> "one"\n'
            '    _ -> "many"\n'
            '  end\n'
            'end\n'
            'let s = classify(5)\n'
            'let moved = s\n'
            'puts moved\n',
            'many\n',
        ),
    ],
}

bad = {
    'wotpp79024': 'let f(a, b) a .. b\nf("only_one")\n',
    'minimalcc79024': 'int main() { break; return 0; }\n',
    'gofra79024': 'func void main\n    + print\nend\n',
    'virec79024': 'puti(42);\n',
    'mollang79024': 'let x = 10; x(5);\n',
    'ruxen79024': 'let a = "hello"\nlet b = a\nputs a\n',
}


def register(reg):
    reg(
        'wotpp79024',
        'qjs',
        ['--std', '--script', '/tools/exp79024a_wotpp79024.js'],
        tests['wotpp79024'],
        'github.com/wotpp/wotpp',
    )
    reg(
        'minimalcc79024',
        'qjs',
        ['--std', '--script', '/tools/exp79024a_minimalcc79024.js'],
        tests['minimalcc79024'],
        'github.com/been-jamming/MinimalCC',
    )
    reg(
        'gofra79024',
        'qjs',
        ['--std', '--script', '/tools/exp79024a_gofra79024.js'],
        tests['gofra79024'],
        'github.com/gofralang/gofra',
    )
    reg(
        'virec79024',
        'qjs',
        ['--std', '--script', '/tools/exp79024a_virec79024.js'],
        tests['virec79024'],
        'github.com/xeouz/virec',
    )
    reg(
        'mollang79024',
        'qjs',
        ['--std', '--script', '/tools/exp79024a_mollang79024.js'],
        tests['mollang79024'],
        'github.com/MoritzKn/mol-lang',
    )
    reg(
        'ruxen79024',
        'qjs',
        ['--std', '--script', '/tools/exp79024a_ruxen79024.js'],
        tests['ruxen79024'],
        'github.com/ruxen-lang/ruxen',
    )
