D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_march(s):
    return _esc_dq(s).replace('$', '\\$')


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii()
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _emit_line_emitter(raw, k, fmt_line, prefix='', suffix=''):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert raw.endswith('\n'), f'{k} print emits trailing newline; raw must end with LF'
    lines = raw[:-1].split('\n')
    parts = [prefix] if prefix else []
    for ln in lines:
        if D in ln:
            lpart, rpart = ln.split(D)
            parts.append(fmt_line(lpart, rpart, has_d=True))
        else:
            parts.append(fmt_line(ln, '', has_d=False))
    if suffix:
        parts.append(suffix)
    return _make_source(raw, ''.join(parts), k)


def emit_basil(raw):
    def fmt(lpart, rpart, has_d):
        mid = (_esc_dq(lpart) + D + _esc_dq(rpart)) if has_d else _esc_dq(lpart)
        return f'println "{mid}"\n'
    return _emit_line_emitter(raw, 'basil81010', fmt)


def emit_march(raw):
    def fmt(lpart, rpart, has_d):
        mid = (_esc_march(lpart) + D + _esc_march(rpart)) if has_d else _esc_march(lpart)
        return f'    println("{mid}")\n'
    return _emit_line_emitter(
        raw,
        'march81010',
        fmt,
        prefix='mod Main do\n  fn main() : () do\n',
        suffix='  end\nend\n',
    )


def emit_tess(raw):
    def fmt(lpart, rpart, has_d):
        mid = (_esc_dq(lpart) + D + _esc_dq(rpart)) if has_d else _esc_dq(lpart)
        return f'    Print.println("{mid}")\n'
    return _emit_line_emitter(
        raw,
        'tess81010',
        fmt,
        prefix='#module main\n#import <Print.tl>\nmain() {\n',
        suffix='    0\n}\n',
    )


def emit_codesi(raw):
    def fmt(lpart, rpart, has_d):
        mid = (_esc_dq(lpart) + D + _esc_dq(rpart)) if has_d else _esc_dq(lpart)
        return f'likho("{mid}")\n'
    return _emit_line_emitter(raw, 'codesi81010', fmt)


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '@'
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


wrap = {
    'basil81010': emit_basil,
    'march81010': emit_march,
    'tess81010': emit_tess,
    'codesi81010': emit_codesi,
}

SPECS = {
    'basil81010': (
        'basil',
        'Context-sensitive functional scripting language with def bindings/functions, lists, indexing, + and println / CPython WASI',
        'https://github.com/basilTeam/basil',
        [
            (
                'def greetings = ["Hello" "Nice to meet you" "Salutations"]\n'
                'def greet name? greeting? =\n'
                '    println greeting + ", " + name + "!"\n'
                'greet "Basil" greetings[1]\n',
                'Nice to meet you, Basil!\n',
            ),
            (
                'def add x? y? = x + y\n'
                'def mul x? y? = x * y\n'
                'println (add (mul 3 4) 5)\n',
                '17\n',
            ),
            (
                'def xs = [10 20 30]\n'
                'println xs[0] + xs[2]\n',
                '40\n',
            ),
            (
                emit_basil('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'def x = [1 2\n',
            'println unknown_var\n',
            'def f x? =\n',
        ],
    ),
    'march81010': (
        'march',
        'Statically typed functional actor language with mod/actor, ADTs, match, |>, and string interpolation / CPython WASI',
        'https://github.com/march-language/march',
        [
            (
                'mod Chat do\n'
                '  needs IO.Console\n'
                '  actor Room do\n'
                '    state { members : List(String) }\n'
                '    init { members: [] }\n'
                '    on Enter(name : String) do\n'
                '      { state with members: Cons(name, state.members) }\n'
                '    end\n'
                '    on Say(from : String, text : String) do\n'
                '      state.members |> List.each(fn m -> println("${m} sees ${from}: ${text}"))\n'
                '      state\n'
                '    end\n'
                '  end\n'
                '  fn main() : () needs IO.Console do\n'
                '    let room = spawn(Room)\n'
                '    send(room, Enter("alice"))\n'
                '    send(room, Say("bob", "hi"))\n'
                '    run_until_idle()\n'
                '  end\n'
                'end\n',
                'alice sees bob: hi\n',
            ),
            (
                'type Tree = Leaf(Int) | Node(Tree, Tree)\n'
                'fn sum_tree(t : Tree) : Int do\n'
                '  match t do\n'
                '    Leaf(n) -> n\n'
                '    Node(l, r) -> sum_tree(l) + sum_tree(r)\n'
                '  end\n'
                'end\n'
                'let t = Node(Leaf(4), Node(Leaf(5), Leaf(6)))\n'
                'println("${sum_tree(t)}")\n',
                '15\n',
            ),
            (
                'fn inc(x : Int) : Int do x + 1 end\n'
                'fn dbl(x : Int) : Int do x * 2 end\n'
                'println("${10 |> inc |> dbl}")\n',
                '22\n',
            ),
            (
                emit_march('a$b"c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a$b"c\\d\nZ\n',
            ),
        ],
        [
            'mod Broken do\n  println("missing end")\n',
            'println(undef_var)\n',
            'fn f(x) : Int do x + 1\n',
        ],
    ),
    'tess81010': (
        'tess',
        'C-transpiled language with #module, #import, generic structs, tagged unions/when and Print.println / CPython WASI',
        'https://github.com/mocompute/tess',
        [
            (
                '#module Point\n'
                'Point[T]: { x: T, y: T }\n'
                'add(p1, p2) { Point(x = p1.x + p2.x, y = p1.y + p2.y) }\n'
                'eq(p1, p2) { p1.x == p2.x && p1.y == p2.y }\n'
                '#module main\n'
                '#import <Print.tl>\n'
                'println = Print.println\n'
                'main() {\n'
                '    a := Point(x = 1.0, y = 2.5)\n'
                '    b := Point(x = 3.0, y = 4.5)\n'
                '    c := a + b\n'
                '    println(f"({c.x:.1f}, {c.y:.1f})")\n'
                '    if a != b { println("different") }\n'
                '    0\n'
                '}\n',
                '(4.0, 7.0)\ndifferent\n',
            ),
            (
                'Shape: | Circle { radius: Float } | Square { length: Float }\n'
                'area(s) {\n'
                '    when s {\n'
                '        c: Circle { c.radius * c.radius * 3 }\n'
                '        sq: Square { sq.length * sq.length }\n'
                '    }\n'
                '}\n'
                'main() {\n'
                '    Print.println(area(Square(length = 6)))\n'
                '    0\n'
                '}\n',
                '36\n',
            ),
            (
                'factorial(n) {\n'
                '    if n <= 1 { 1 } else { n * factorial(n - 1) }\n'
                '}\n'
                'main() {\n'
                '    Print.println(factorial(5))\n'
                '    0\n'
                '}\n',
                '120\n',
            ),
            (
                emit_tess('a"b\\c\n{not_fstr}\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\n{not_fstr}\nZ\n',
            ),
        ],
        [
            'helper() { 1 }\n',
            'main() { Print.println(missing_sym) }\n',
            'main() { if 1 { Print.println("unclosed") }\n',
        ],
    ),
    'codesi81010': (
        'codesi',
        'Hinglish scripting language with likho, agar/ya_phir/nahi_to, har..se..tak, karya/vapas and class/banao / CPython WASI',
        'https://github.com/codesi-lang/codesi',
        [
            (
                'class Student {\n'
                '    banao(naam, marks) {\n'
                '        ye.naam = naam\n'
                '        ye.marks = marks\n'
                '    }\n'
                '    karya grade() {\n'
                '        agar (ye.marks >= 90) { vapas "A+" }\n'
                '        ya_phir (ye.marks >= 75) { vapas "A" }\n'
                '        nahi_to { vapas "B" }\n'
                '    }\n'
                '}\n'
                's1 = new Student("Rishaank", 95)\n'
                'likho(s1.naam, s1.grade())\n',
                'Rishaank A+\n',
            ),
            (
                'sum = 0\n'
                'har i se 1 tak 5 {\n'
                '    sum += i\n'
                '}\n'
                'likho("sum=" + string_bnao(sum))\n',
                'sum=15\n',
            ),
            (
                'arr = [1, 2]\n'
                'arr.push(3)\n'
                'likho(lambai(arr), math_power(2, 4))\n',
                '3 16\n',
            ),
            (
                emit_codesi('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'agar (1 == 1) { likho("oops")\n',
            'likho(unknown_var)\n',
            'karya bad(x { vapas x }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81010.py', k], tests, ref)
