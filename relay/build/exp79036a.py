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


def _escape_c_str(s):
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


def emit_molten(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if raw.endswith('\n'):
        prog = 'println("' + _escape_c_str(left) + '" + "' + D + '" + "' + _escape_c_str(right[:-1]) + '")\n'
    else:
        prog = 'print("' + _escape_c_str(left) + '" + "' + D + '" + "' + _escape_c_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_litan(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if raw.endswith('\n'):
        prog = 'function main() {\n    std::println("' + _escape_c_str(left) + '" + "' + D + '" + "' + _escape_c_str(right[:-1]) + '");\n}\n'
    else:
        prog = 'function main() {\n    std::print("' + _escape_c_str(left) + '" + "' + D + '" + "' + _escape_c_str(right) + '");\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def _pascal_args(s):
    if not s:
        return []
    args = []
    buf = []
    for c in s:
        o = ord(c)
        if o < 32 or o == 127:
            if buf:
                args.append("'" + ''.join(buf) + "'")
                buf = []
            args.append(f'chr({o})')
        elif c == "'":
            buf.append("''")
        else:
            buf.append(c)
    if buf:
        args.append("'" + ''.join(buf) + "'")
    return args


def emit_minipascal(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    args = _pascal_args(left) + ["'" + D + "'"] + _pascal_args(right)
    prog = 'PROGRAM Relay;\nBEGIN\n  write(' + ', '.join(args) + ');\nEND.\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_orth(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = [
        'proc main with 0 out 0 in',
        '    s "' + _escape_c_str(left) + '" puts',
        '    s "' + D + '" puts',
        '    s "' + _escape_c_str(right) + '" puts',
        'end',
    ]
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'molten79036': ['molten', 'ML/Rust/Python-inspired compiled language (fn, let, records, classes, enums, match) / QuickJS WASI'],
    'litan79036': ['Litan', 'Dynamically typed C-like language (function, lambda captures, reflect, std::struct) / QuickJS WASI'],
    'minipascal79036': ['minipascal-compiler', 'MiniPascal subset (PROGRAM, VAR, ARRAY, overloaded PROCEDURE/FUNCTION, write) / QuickJS WASI'],
    'orth79036': ['orth', 'Statically typed stack-based language (proc main, @define, var/hold/deref, mem, while/if) / QuickJS WASI'],
}

wrap = {
    'molten79036': emit_molten,
    'litan79036': emit_litan,
    'minipascal79036': emit_minipascal,
    'orth79036': emit_orth,
}

tests = {
    'molten79036': [
        (
            "fn fac(x) {\n    if x < 1 then\n        1\n    else\n        x * fac(x - 1)\n}\nprintln(str(fac(10)))\n",
            '3628800\n',
        ),
        (
            "let rec = { i = 1, s = \"String\", r = 4.5 }\nlet newrec = { rec with s = \"Updated\" }\nlet msg = match { num = 10, name = \"Ten\" } with\n| { num = 10, name = value } => value\n| { num = _, name = value } => value\nprintln(msg + \"|\" + newrec.s)\n",
            'Ten|Updated\n',
        ),
        (
            "class Foo {\n    val mut name: String\n    fn new(self, name) {\n        self.name = name\n    }\n    fn get(self) => self.name\n}\nclass Bar extends Foo {\n    fn get(self, title) => self.name + \" \" + title\n}\nenum Value =\n| None\n| String(String)\nlet bar = new Bar(\"Mischief\")\nlet v = Value::String(\"Hey\")\nlet s = match v with\n| Value::String(x) => x\n| _ => \"none\"\nprintln(bar.get(\"The Cat\") + \"|\" + s)\n",
            'Mischief The Cat|Hey\n',
        ),
    ],
    'litan79036': [
        (
            "function use_lambda(fx) {\n    return fx(1, 2);\n}\nfunction make_lambda(c) => lambda[c](a, b) => (a + b + c)\nfunction main() {\n    std::println(use_lambda(make_lambda(3)));\n}\n",
            '6\n',
        ),
        (
            "function main() {\n    var object = std::struct();\n    object.foo = 42;\n    object.bar = 1337;\n    std::println(object.foo);\n    std::println(object.bar);\n}\n",
            '42\n1337\n',
        ),
        (
            "function fact(n) {\n    if (n <= 1) return 1;\n    return n * fact(n - 1);\n}\nfunction main() {\n    std::println(\"Line: \" + std::str(reflect(line)) + \" | \" + std::str(fact(5)));\n}\n",
            'Line: 6 | 120\n',
        ),
    ],
    'minipascal79036': [
        (
            "PROGRAM FactTest;\nFUNCTION Fact(n : INTEGER) : INTEGER;\nBEGIN\n  IF n <= 1 THEN\n    RETURN 1\n  ELSE\n    RETURN n * Fact(n - 1);\nEND;\nBEGIN\n  writeln(Fact(6));\nEND.\n",
            '720\n',
        ),
        (
            "PROGRAM OverloadTest;\nFUNCTION Add(a, b : INTEGER) : INTEGER;\nBEGIN\n  RETURN a + b;\nEND;\nFUNCTION Add(a, b, c : INTEGER) : INTEGER;\nBEGIN\n  RETURN a + b + c;\nEND;\nBEGIN\n  writeln(Add(2, 3));\n  writeln(Add(3, 4, 5));\nEND.\n",
            '5\n12\n',
        ),
        (
            "PROGRAM ArrayLoop;\nVAR\n  arr : ARRAY [1..4] OF INTEGER;\n  i : INTEGER;\nBEGIN\n  i := 1;\n  WHILE i <= 4 DO\n  BEGIN\n    arr[i] := i * 10;\n    i := i + 1;\n  END;\n  i := 1;\n  WHILE i <= 4 DO\n  BEGIN\n    write(arr[i]);\n    IF i < 4 THEN write(' ');\n    i := i + 1;\n  END;\n  writeln('');\nEND.\n",
            '10 20 30 40\n',
        ),
    ],
    'orth79036': [
        (
            "proc main with 0 out 0 in\n    i 10 i 10 + i 20 ==\n    if\n        s \"eq\\n\" puts\n    else\n        s \"neq\\n\" puts\n    end\nend\n",
            'eq\n',
        ),
        (
            "@define LEN i 3\nproc main with 0 out 0 in\n    i32 0 while dup LEN > do\n        dup dup i8 97 + swap mem + swap .\n        i32 1 +\n    end drop\n    LEN mem i 0 + dump_mem\nend\n",
            'abc',
        ),
        (
            "proc main with 0 out 0 in\n    var some_number = i64 57\n    i 60\n    hold some_number set_number\n    hold some_number deref putui\nend\n",
            '60',
        ),
    ],
}

bad = {
    'molten79036': "let x = (1 + )\nprintln(str(x))\n",
    'litan79036': "function main() {\n    var x = ;\n}\n",
    'minipascal79036': "PROGRAM Bad;\nVAR x : INTEGER;\nBEGIN\n  x := 'oops';\nEND.\n",
    'orth79036': "proc main with 0 out 0 in\n    puts\nend\n",
}


def register(reg):
    meta = {
        'molten79036': 'github.com/transistorfet/molten',
        'litan79036': 'github.com/SeraKatha/Litan',
        'minipascal79036': 'github.com/TarekMineRoyal/minipascal-compiler',
        'orth79036': 'github.com/MkWilp-boot/orth',
    }
    for k, ref in meta.items():
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79036a_{k}.js'],
            tests[k],
            ref,
        )
