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


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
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


def emit_eo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        "[args] > app\n"
        "  seq > @\n"
        "    *\n"
        f'      stdout "{_escape_c_double(left)}"\n'
        f'      stdout "{D}"\n'
        f'      stdout "{_escape_c_double(right)}"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_litac(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'import "std/libc"\n\n'
        'func main(len:i32, args:**char):i32 {\n'
        f'    printf("%s", "{_escape_c_double(left)}")\n'
        f'    printf("%s", "{D}")\n'
        f'    printf("%s", "{_escape_c_double(right)}")\n'
        '    return 0\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_ultraviolet(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'public procedure main(ctx: Context) -> i32 {\n'
        '    let io: $IO = ctx.io\n'
        f'    let r1: Outcome<(), IoError> = io~>write_file("/dev/stdout", bytes::view_string("{_escape_c_double(left)}"))\n'
        f'    let r2: Outcome<(), IoError> = io~>write_file("/dev/stdout", bytes::view_string("{D}"))\n'
        f'    let r3: Outcome<(), IoError> = io~>write_file("/dev/stdout", bytes::view_string("{_escape_c_double(right)}"))\n'
        '    return if r3 is {\n'
        '        @Value { 0 }\n'
        '        @Error { 1 }\n'
        '    }\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'eo79005': ['eo', 'EOLANG pure OOP phi-calculus language ([args] > app, @ decoration, seq, malloc.for, while, stdout) / QuickJS WASI'],
    'litac79005': ['litac-lang', 'LitaC C-like systems language (func, struct, union, trait, defer, switch, printf, verbatim strings) / QuickJS WASI'],
    'ultraviolet79005': ['ultraviolet', 'Ultraviolet capability-safe language (procedure, modal, region/frame, Outcome, io~>write_file) / QuickJS WASI'],
}

wrap = {
    'eo79005': emit_eo,
    'litac79005': emit_litac,
    'ultraviolet79005': emit_ultraviolet,
}

tests = {
    'eo79005': [
        (
            "# Just prints hello.\n\n"
            "[args] > app\n"
            "  stdout > @\n"
            '    "Hello, world!\\n"\n',
            'Hello, world!\n',
        ),
        (
            "[] > app\n"
            '  stdout (msg "Jeffrey") > @\n'
            "  [name] > msg\n"
            '    "Hello, %s!".printf (* name) > @\n',
            'Hello, Jeffrey!',
        ),
        (
            "[args] > app\n"
            "  malloc.for > @\n"
            "    2\n"
            "    [^ x] >>\n"
            "      while > @\n"
            "        ^.x.as-number.lt 6 > [^ i] >>\n"
            "        seq * > [^ i] >>\n"
            "          stdout\n"
            '            "%d x %1$d = %d\\n".printf\n'
            "              *\n"
            "                ^.x.as-number\n"
            "                ^.x.as-number.times ^.x.as-number\n"
            "          ^.x.put\n"
            "            ^.x.as-number.plus 1\n",
            '2 x 2 = 4\n3 x 3 = 9\n4 x 4 = 16\n5 x 5 = 25\n',
        ),
    ],
    'litac79005': [
        (
            'import "std/libc"\n\n'
            'struct Vec2 {\n'
            '    x: i32\n'
            '    y: i32\n'
            '}\n\n'
            'func (v: Vec2) sum() : i32 {\n'
            '    return v.x + v.y\n'
            '}\n\n'
            'func main(len:i32, args:**char):i32 {\n'
            '    var v = Vec2 { .x = 19, .y = 23 }\n'
            '    printf("sum=%d\\n", v.sum())\n'
            '    return 0\n'
            '}\n',
            'sum=42\n',
        ),
        (
            'import "std/libc" as c\n\n'
            'func main(len:i32, args:**char):i32 {\n'
            '    if (true) {\n'
            '        defer c::printf(" there\\n")\n'
            '        c::printf("Hi")\n'
            '    }\n'
            '    for (var j = 0; j < 3; j += 1) {\n'
            '        switch (j) {\n'
            '            case 0: c::printf("A")\n'
            '                break\n'
            '            case 1: c::printf("B")\n'
            '                break\n'
            '            default: c::printf("C")\n'
            '        }\n'
            '    }\n'
            '    return 0\n'
            '}\n',
            'Hi there\nABC',
        ),
        (
            'import "std/libc"\n\n'
            'func Add(a: i32, b: i32) : i32 {\n'
            '    return a + b\n'
            '}\n\n'
            'func main(len:i32, args:**char):i32 {\n'
            '    var nums = []i32 { 10, 20, 30 }\n'
            '    var s = """line1\nline2"""\n'
            '    printf("%s:%d", s, Add(nums[0], nums[2]))\n'
            '    goto done\n'
            '    printf("NOPE")\n'
            'done:\n'
            '    return 0\n'
            '}\n',
            'line1\nline2:40',
        ),
    ],
    'ultraviolet79005': [
        (
            'public procedure main(ctx: Context) -> i32 {\n'
            '    let io: $IO = ctx.io\n'
            '    let r: Outcome<(), IoError> = io~>write_file(\n'
            '        "/dev/stdout",\n'
            '        bytes::view_string("Hello, Ultraviolet!\\n")\n'
            '    )\n'
            '    return if r is {\n'
            '        @Value { 0 }\n'
            '        @Error { 1 }\n'
            '    }\n'
            '}\n',
            'Hello, Ultraviolet!\n',
        ),
        (
            'public modal Counter {\n'
            '    @Idle {\n'
            '        public transition start(val: i32) -> @Running {\n'
            '            return Counter@Running { n: val }\n'
            '        }\n'
            '    }\n'
            '    @Running {\n'
            '        public n: i32\n'
            '        public procedure get(~) -> i32 {\n'
            '            return this.n\n'
            '        }\n'
            '    }\n'
            '}\n\n'
            'public procedure compute() -> i32 {\n'
            '    var sum: i32 = 0\n'
            '    region as scratch {\n'
            '        let arr: Ptr<[i32; 3]> = scratch ^ [4, 5, 6]\n'
            '        frame {\n'
            '            let v: i32 = ^10\n'
            '            sum = v + arr[1]\n'
            '        }\n'
            '    }\n'
            '    return sum\n'
            '}\n\n'
            'public procedure main(ctx: Context) -> i32 {\n'
            '    let io: $IO = ctx.io\n'
            '    let c = Counter@Idle {}.start(compute())\n'
            '    let msg = if c.get() == 15 { "modal:15\\n" } else { "fail\\n" }\n'
            '    io~>write_file("/dev/stdout", bytes::view_string(msg))\n'
            '    return 0\n'
            '}\n',
            'modal:15\n',
        ),
        (
            'public procedure worker(counter: shared i32) -> i32 {\n'
            '    var observed: i32 = 0\n'
            '    %write counter {\n'
            '        counter = counter + 1\n'
            '        observed = counter\n'
            '    }\n'
            '    return observed\n'
            '}\n\n'
            'public procedure main(ctx: Context) -> i32 {\n'
            '    var counter: shared i32 = 0\n'
            '    let total: i32 = parallel ctx~>cpu() {\n'
            '        let task_a: Spawned<i32> = spawn [name: "a"] { worker(counter) }\n'
            '        let task_b: Spawned<i32> = spawn [name: "b"] { worker(counter) }\n'
            '        (wait task_a) + (wait task_b)\n'
            '    }\n'
            '    let io: $IO = ctx.io\n'
            '    if total == 3 {\n'
            '        io~>write_file("/dev/stdout", bytes::view_string("par=3"))\n'
            '    }\n'
            '    return 0\n'
            '}\n',
            'par=3',
        ),
    ],
}

bad = {
    'eo79005': '[args] > broken\n  stdout "no app object" > @\n',
    'litac79005': 'func not_main():i32 {\n    return 0\n}\n',
    'ultraviolet79005': 'public procedure main(ctx: Context) -> i32 {\n    let x: i32 = 1\n    x = 2\n    return 0\n}\n',
}


def register(reg):
    reg(
        'eo79005',
        'qjs',
        ['--std', '--script', '/tools/exp79005a_eo79005.js'],
        tests['eo79005'],
        'github.com/objectionary/eo',
    )
    reg(
        'litac79005',
        'qjs',
        ['--std', '--script', '/tools/exp79005a_litac79005.js'],
        tests['litac79005'],
        'github.com/tonysparks/litac-lang',
    )
    reg(
        'ultraviolet79005',
        'qjs',
        ['--std', '--script', '/tools/exp79005a_ultraviolet79005.js'],
        tests['ultraviolet79005'],
        'github.com/blacklight-foundation/ultraviolet',
    )
