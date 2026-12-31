D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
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


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o == 7: out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _line(s):
    if not s.endswith('\n'):
        raise ValueError('newline-printing language requires trailing LF')
    return s[:-1]


def emit_potter(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = _line(raw).split(D)
    prog = '~Revelio "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def _escape_shsub(s):
    return s.replace('<%', '<%%').replace('%>', '%%>')


def emit_shsub(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = _escape_shsub(left) + D + _escape_shsub(right)
    res = Source(prog)
    res.raw = raw
    return res


def emit_quant(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = _line(raw).split(D)
    prog = (
        'load "std::io";\n'
        'using std::io;\n\n'
        '@entry i32 main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_tunalang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = _line(raw).split(D)
    prog = 'puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'potter79002': ['potterscript', 'Wizarding-world spell-casting esolang (~Revelio, ~Engorgio, ~Incendio, ~WingardiumLeviosa, ~PetrificusTotalus, quidditch/snitch) / QuickJS WASI'],
    'shsub79002': ['shsub', 'Shell template language (<% cmd %>, <%= expr %>, <%! comment %>, -%>, <%% / %%>) / QuickJS WASI'],
    'quant79002': ['quant', 'OS-agnostic systems language (@entry, mut/immutable bindings, explicit as-casting, std::io println) / QuickJS WASI'],
    'tunalang79002': ['tunalang', 'Tuna dynamically typed Pratt-parsed language (let, fn closures, lists, maps, index, puts/len/first/rest/push) / QuickJS WASI'],
}

wrap = {
    'potter79002': emit_potter,
    'shsub79002': emit_shsub,
    'quant79002': emit_quant,
    'tunalang79002': emit_tunalang,
}

tests = {
    'potter79002': [
        (
            '~Revelio "Hello World!"\n',
            'Hello World!\n',
        ),
        (
            'index = 0\n'
            'quidditch {\n'
            '  snake = ~Serpensortia\n'
            '  ~WingardiumLeviosa snake\n'
            '  snake = snake + "cast"\n'
            '  ~Incendio snake\n'
            '  ~Revelio snake\n'
            '  ~Engorgio index\n'
            '  if index == 2 {\n'
            '    snitch\n'
            '  }\n'
            '}\n',
            '🐍\ncast🔥\n🐍\ncast🔥\n',
        ),
        (
            'word = "Magic"\n'
            '~Engorgio word\n'
            'count = 3\n'
            '~Reducio count\n'
            '~PetrificusTotalus count\n'
            'out = ~Aguamenti + word + count + ~OculusReparo\n'
            '~Revelio out\n',
            '💦MAGIC2👓\n',
        ),
    ],
    'shsub79002': [
        (
            '<ul>\n'
            '<%! loop items -%>\n'
            '<%for i in a b; do-%>\n'
            '<%  title="Item-$i"-%>\n'
            '\t<li><%="$title"%></li>\n'
            '<%done-%>\n'
            '</ul>\n',
            '<ul>\n\t<li>Item-a</li>\n\t<li>Item-b</li>\n</ul>\n',
        ),
        (
            '<%x=3-%>\n'
            '<%if [ "$x" -gt 2 ]; then-%>\n'
            '<%%ok%%>:<%=$((x * 4 + 1))%>\n'
            '<%else-%>\n'
            'no\n'
            '<%fi-%>\n',
            '<%ok%>:13\n',
        ),
        (
            '<%n=0-%>\n'
            '<%while [ "$n" -lt 3 ]; do-%>\n'
            '<%printf "%d," "$n"-%>\n'
            '<%n=$((n + 1))-%>\n'
            '<%done-%>\n'
            'done\n',
            '0,1,2,done\n',
        ),
    ],
    'quant79002': [
        (
            'load "std::io";\n'
            'using std::io;\n\n'
            '@entry i32 main() {\n'
            '    i32 value = 10;\n'
            '    mut i32 result = value + 2;\n'
            '    if (value > 5) {\n'
            '        result = 0;\n'
            '    } else {\n'
            '        result = 1;\n'
            '    }\n'
            '    str msg = result as str;\n'
            '    println(msg);\n'
            '    return 0;\n'
            '}\n',
            '0\n',
        ),
        (
            'load "std::io";\n'
            'using std::io;\n\n'
            'i32 fact(i32 n) {\n'
            '    if (n <= 1) {\n'
            '        return 1;\n'
            '    }\n'
            '    return n * fact(n - 1);\n'
            '}\n\n'
            '@entry i32 main() {\n'
            '    i32 f = fact(5);\n'
            '    println("5! = " + (f as str));\n'
            '    return 0;\n'
            '}\n',
            '5! = 120\n',
        ),
        (
            'load "std::io";\n'
            'using std::io;\n\n'
            '@entry i32 main() {\n'
            '    mut i32 i = 0;\n'
            '    mut str acc = "Quant";\n'
            '    while (i < 3) {\n'
            '        acc = acc + "!";\n'
            '        i = i + 1;\n'
            '    }\n'
            '    println(acc);\n'
            '    return 0;\n'
            '}\n',
            'Quant!!!\n',
        ),
    ],
    'tunalang79002': [
        (
            'let name = "Tunalang";\n'
            'let data = {"name": name, "version": "v1.0.0"};\n'
            'let printdata = fn(d) {\n'
            '    puts(d["name"] + " - " + d["version"]);\n'
            '};\n'
            'printdata(data);\n',
            'Tunalang - v1.0.0\n',
        ),
        (
            'let fibonacci = fn(x) {\n'
            '    if (x == 0) { 0 } else {\n'
            '        if (x == 1) { return 1; } else { fibonacci(x - 1) + fibonacci(x - 2); }\n'
            '    }\n'
            '};\n'
            'let map = fn(arr, f) {\n'
            '    let iter = fn(arr, accumulated) {\n'
            '        if (len(arr) == 0) { accumulated } else { iter(rest(arr), push(accumulated, f(first(arr)))); }\n'
            '    };\n'
            '    iter(arr, []);\n'
            '};\n'
            'let numbers = [1, 1 + 1, 4 - 1, 2 * 2, 2 + 3, 12 / 2];\n'
            'puts(map(numbers, fibonacci));\n',
            '[1, 1, 2, 3, 5, 8]\n',
        ),
        (
            'let makeAdder = fn(a) { fn(b) { a + b } };\n'
            'let addTen = makeAdder(10);\n'
            'puts(addTen(5));\n'
            'puts(!true);\n'
            'puts(len("tunalang"));\n',
            '15\nfalse\n8\n',
        ),
    ],
}

bad = {
    'potter79002': 'x = 1\n~PetrificusTotalus x\nx = 2\n',
    'shsub79002': 'hello <% x=1\n',
    'quant79002': 'load "std::io";\nusing std::io;\n@entry i32 main() {\n    i32 x = 1;\n    x = 2;\n    return 0;\n}\n',
    'tunalang79002': 'puts(1 + "a");\n',
}


def register(reg):
    reg(
        'potter79002',
        'qjs',
        ['--std', '--script', '/tools/exp79002a_potter79002.js'],
        tests['potter79002'],
        'github.com/fmiras/potterscript',
    )
    reg(
        'shsub79002',
        'qjs',
        ['--std', '--script', '/tools/exp79002a_shsub79002.js'],
        tests['shsub79002'],
        'github.com/dongyx/shsub',
    )
    reg(
        'quant79002',
        'qjs',
        ['--std', '--script', '/tools/exp79002a_quant79002.js'],
        tests['quant79002'],
        'github.com/quant-lang/quant',
    )
    reg(
        'tunalang79002',
        'qjs',
        ['--std', '--script', '/tools/exp79002a_tunalang79002.js'],
        tests['tunalang79002'],
        'github.com/manishmeganathan/tunalang',
    )
