D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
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
        tag = '~T%d~' % i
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
        "print(('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "').replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _emit_line_calls(raw, prefix_fn, suffix_fn, line_fmt, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError(f'{k} wrapper requires trailing LF')
    parts = [prefix_fn] if prefix_fn else []
    for ln in raw[:-1].split('\n'):
        if D in ln:
            left, right = ln.split(D)
            esc_ln = _escape_c_double(left) + D + _escape_c_double(right)
        else:
            esc_ln = _escape_c_double(ln)
        parts.append(line_fmt.format(esc_ln))
    if suffix_fn:
        parts.append(suffix_fn)
    return _make_source(raw, ''.join(parts), k)


def emit_zsp(raw):
    return _emit_line_calls(raw, '', '', 'put "{}"\n', 'zsp82035')


def emit_tuz(raw):
    return _emit_line_calls(
        raw,
        'extern fn puts(s: *u8) -> i32;\nfn main() -> i32 {\n',
        '  return 0;\n}\n',
        '  puts("{}");\n',
        'tuz82035',
    )


def emit_anal(raw):
    return _emit_line_calls(
        raw,
        'ANAL "emit" VERSION 1\n',
        '',
        'PUSH "{}" DISCHARGE\n',
        'anal82035',
    )


def emit_kitler(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'Console.Write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'kitler82035')


def emit_xq(raw):
    return _emit_line_calls(
        raw,
        'function main(this: Process<int>): void {\n',
        '}\n',
        '  console.log("{}");\n',
        'xq82035',
    )


def emit_vero(raw):
    return _emit_line_calls(raw, '', '', 'print("{}")\n', 'vero82035')


wrap = {
    'zsp82035': emit_zsp,
    'tuz82035': emit_tuz,
    'anal82035': emit_anal,
    'kitler82035': emit_kitler,
    'xq82035': emit_xq,
    'vero82035': emit_vero,
}


# ---------------------------------------------------------------------------
# Positive & negative test suites
# ---------------------------------------------------------------------------

_ZSP_FIZZ = (
    'mod a b {\n'
    '    r = a\n'
    '    loop {\n'
    '        r = r - b\n'
    '        if r < b {\n'
    '            return r\n'
    '        }\n'
    '    }\n'
    '}\n'
    'for counter 1 counter < 16 counter = counter + 1 {\n'
    '    by3 = (mod counter 3) == 0\n'
    '    by5 = (mod counter 5) == 0\n'
    '    if by3 && by5 {\n'
    '        put "FizzBuzz"\n'
    '    } else {\n'
    '        if by3 && (by5 == false) {\n'
    '            put "Fizz"\n'
    '        }\n'
    '        if by5 && (by3 == false) {\n'
    '            put "Buzz"\n'
    '        }\n'
    '        if (by5 == false) && (by3 == false) {\n'
    '            put counter\n'
    '        }\n'
    '    }\n'
    '}\n'
)

_ZSP_FIB = (
    'fib n {\n'
    '    if n < 2 {\n'
    '        return n\n'
    '    }\n'
    '    return (fib (n - 1)) + (fib (n - 2))\n'
    '}\n'
    'put (fib 10)\n'
)

_ZSP_COLL = (
    'arr = [10, 20, 30]\n'
    'obj = {name: "zsp", ok: true}\n'
    'put arr[1] + arr[2]\n'
    'put obj.name\n'
)

_TUZ_FACT = (
    'extern fn puts(s: *u8) -> i32;\n'
    'fn factorial(n: int) -> int {\n'
    '    if n <= 1 {\n'
    '        return 1;\n'
    '    }\n'
    '    return n * factorial(n - 1);\n'
    '}\n'
    'fn main() -> int {\n'
    '    let f = factorial(5);\n'
    '    if f == 120 {\n'
    '        puts("120");\n'
    '    } else {\n'
    '        puts("ERR");\n'
    '    }\n'
    '    return 0;\n'
    '}\n'
)

_TUZ_LOOP_PTR = (
    'extern fn puts(s: *u8) -> i32;\n'
    'fn main() -> i32 {\n'
    '    let mut sum: i32 = 0;\n'
    '    for i = 1, 6 {\n'
    '        sum = sum + i;\n'
    '    }\n'
    '    let ptr: *i32 = &sum;\n'
    '    *ptr = *ptr + 27;\n'
    '    if sum == 42 {\n'
    '        puts("ok42");\n'
    '    }\n'
    '    return 0;\n'
    '}\n'
)

_TUZ_PUTCHAR = (
    'extern fn putchar(c: i32) -> i32;\n'
    'fn main() -> i32 {\n'
    '    let mut c = 65;\n'
    '    while c < 68 {\n'
    '        putchar(c);\n'
    '        c = c + 1;\n'
    '    }\n'
    '    putchar(10);\n'
    '    return 0;\n'
    '}\n'
)

_ANAL_PASSAGE = (
    'ANAL "square_loop" VERSION 1\n'
    'PASSAGE square:\n'
    '  DUP MUL\n'
    'EXIT\n'
    'PUSH 7 ENTER square DISCHARGE\n'
    'PUSH "ok" PUSH "!" ADD DISCHARGE\n'
)

_ANAL_CONSENT = (
    'ANAL "consent_and_cavity" VERSION 4\n'
    'BUFFER 3\n'
    'DUP PREP PUSH 99 STORE 1\n'
    'LOAD 1 DISCHARGE\n'
    'PUSH 10 PUSH 20\n'
    'CONSENT FLUSH\n'
    'DEPTH DISCHARGE\n'
)

_ANAL_DILATE = (
    'ANAL "countdown" VERSION 3\n'
    'PUSH 3 DUP PUSH 0 GT\n'
    'DILATE\n'
    '  DUP DISCHARGE\n'
    '  PUSH 1 SUB\n'
    '  DUP PUSH 0 GT\n'
    'CONSTRICT\n'
    'POP\n'
)

_KITLER_LOOP_SWITCH = (
    '<-- Loop and switch control -->\n'
    'NewVar sum = 0\n'
    'for i in Range(1, 6) run:\n'
    '    sum += i\n'
    'end\n'
    'switch sum run:\n'
    '    case 15:\n'
    '        Console.Write("sum=15\\n")\n'
    '        break\n'
    '    default:\n'
    '        Console.Write("bad\\n")\n'
    'end\n'
)

_KITLER_CLASS_FUNC = (
    'NewFunc Clamp(x, lo) (\n'
    '    return Max(x, lo)\n'
    ')\n'
    'NewClass Player [\n'
    '    NewVar hp = 100\n'
    '    NewFunc Hit(dmg) (\n'
    '        this.hp -= Clamp(dmg, 0)\n'
    '    )\n'
    ']\n'
    'projectSpace Game [\n'
    '    Game.WhenRan[\n'
    '        NewVar p = New Player()\n'
    '        p.Hit(35)\n'
    '        Console.Write("hp=" + p.hp + "\\n")\n'
    '    ]\n'
    ']\n'
)

_KITLER_WHILE = (
    'NewVar n = 4\n'
    'NewVar acc = 1\n'
    'while n > 1 run:\n'
    '    acc = acc * n\n'
    '    n -= 1\n'
    'end\n'
    'Console.Write("fact=" + acc + "\\n")\n'
)

_XQ_CLUSTER = (
    'import * as node from "std/node";\n'
    'type Job = { type: "square"; n: int; reply: Pid<int> };\n'
    'export function worker(this: Process<Job>): void {\n'
    '  receive {\n'
    '    { type: "square", n, reply } => {\n'
    '      reply.send(n * n);\n'
    '      worker();\n'
    '    },\n'
    '  }\n'
    '}\n'
    'function main(this: Process<int>): void {\n'
    '  node.start({ name: "a", host: "10.0.0.1" });\n'
    '  node.connect("b@10.0.0.2:4370");\n'
    '  const w = node.spawn("b", worker);\n'
    '  if (!w.ok) return;\n'
    '  w.value.send({ type: "square", n: 12, reply: self() });\n'
    '  receive {\n'
    '    n => console.log("b says:", n),\n'
    '  }\n'
    '}\n'
)

_XQ_REC = (
    'function fib(n: int): int {\n'
    '  if (n <= 1) return n;\n'
    '  return fib(n - 1) + fib(n - 2);\n'
    '}\n'
    'function main(this: Process<int>): void {\n'
    '  console.log("fib8=", fib(8));\n'
    '}\n'
)

_XQ_TWO_MSGS = (
    'export function adder(this: Process<any>): void {\n'
    '  receive {\n'
    '    { a, b, reply } => {\n'
    '      reply.send(a + b);\n'
    '      adder();\n'
    '    },\n'
    '  }\n'
    '}\n'
    'function main(this: Process<int>): void {\n'
    '  const w = node.spawn("local", adder);\n'
    '  w.value.send({ a: 19, b: 23, reply: self() });\n'
    '  receive {\n'
    '    v => console.log(v),\n'
    '  }\n'
    '}\n'
)

_VERO_RUN_IMPLICIT = (
    '// Implicit multiplication and run blocks\n'
    'number x = 5\n'
    'run calc {\n'
    '    print(2(x) + 5(3 + 2))\n'
    '}\n'
    'x = 7\n'
    'run calc\n'
)

_VERO_NS_ENUM = (
    'enum Color {\n'
    '    RED,\n'
    '    BLUE\n'
    '}\n'
    'namespace Animal {\n'
    '    speak(Number n) -> Number {\n'
    '        return 3(n)\n'
    '    }\n'
    '}\n'
    'namespace Dog inherits Animal\n'
    'local Color c = Color.BLUE\n'
    'print(c)\n'
    'print(Dog.speak(14))\n'
)

_VERO_INSTANCE_OVERLOAD = (
    '""" multiline\ncomment """\n'
    'inst = Instance()\n'
    'inst._name = "Cleo"\n'
    'property inst.name {\n'
    '    setter [string s] {\n'
    '        inst._name = s\n'
    '    }\n'
    '    getter -> string {\n'
    '        return inst._name.lower()\n'
    '    }\n'
    '}\n'
    'overload +[inst, string addend] -> string {\n'
    '    return inst.name + addend\n'
    '}\n'
    'print(inst + "n")\n'
    'print(#"vero")\n'
)

SPECS = {
    'zsp82035': (
        'zsp',
        'Dynamic imperative/functional language with functions, loop/for, and put / CPython WASI',
        'https://github.com/velzie/zsp',
        [
            (
                _ZSP_FIZZ,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
            ),
            (_ZSP_FIB, '55\n'),
            (_ZSP_COLL, '50\nzsp\n'),
            (emit_zsp('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'put "unterminated\n',
            'put unknown_var\n',
            'put 10 / 0\n',
        ],
    ),
    'tuz82035': (
        'tuz-lang',
        'Statically-typed Rust/C-inspired LLVM language with fn, let/mut, pointers, and extern fn puts / CPython WASI',
        'https://github.com/elvisoric/tuz-lang',
        [
            (_TUZ_FACT, '120\n'),
            (_TUZ_LOOP_PTR, 'ok42\n'),
            (_TUZ_PUTCHAR, 'ABC\n'),
            (emit_tuz('x"y\\z\n__INSERT_TABLE__\n').replace(D, 'Q'), 'x"y\\z\nQ\n'),
        ],
        [
            'fn helper() -> int { return 1; }\n',
            'fn main() -> int { let x = 1; x = 2; return x; }\n',
            'extern fn puts(s: *u8) -> i32;\nfn main() -> int { puts("bad); return 0; }\n',
        ],
    ),
    'anal82035': (
        'anal',
        'Consent-enforced stack language with PREP/CONSENT latches, PASSAGE, DILATE/CONSTRICT, and CAVITY / CPython WASI',
        'https://github.com/anal-lang/anal',
        [
            (_ANAL_PASSAGE, '49\nok!\n'),
            (_ANAL_CONSENT, '99\n0\n'),
            (_ANAL_DILATE, '3\n2\n1\n'),
            (emit_anal('line1\n__INSERT_TABLE__\n').replace(D, 'T'), 'line1\nT\n'),
        ],
        [
            'PUSH "no_header" DISCHARGE\n',
            'ANAL "tight" VERSION 1\nPUSH 1 PUSH 0 INSERT\n',
            'ANAL "refuse" VERSION 1\nPUSH 1 FLUSH\n',
        ],
    ),
    'kitler82035': (
        'Kitler',
        'Imperative/OO game & app scripting language with NewVar/NewFunc/NewClass/Range/switch and Console.Write / CPython WASI',
        'https://github.com/Nitogx/Kitler',
        [
            (_KITLER_LOOP_SWITCH, 'sum=15\n'),
            (_KITLER_CLASS_FUNC, 'hp=65\n'),
            (_KITLER_WHILE, 'fact=24\n'),
            (emit_kitler('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'K'), 'a"b\\c\nd\nK'),
        ],
        [
            '<-- unclosed comment\nConsole.Write("x")\n',
            'Console.Write(missing_symbol)\n',
            'NewVar x = 10 / 0\n',
        ],
    ),
    'xq82035': (
        'xq',
        'Actor-model compiled language with Process<T>, spawn/send/receive pattern matching, and console.log / CPython WASI',
        'https://github.com/akainq/xq',
        [
            (_XQ_CLUSTER, 'b says: 144\n'),
            (_XQ_REC, 'fib8= 21\n'),
            (_XQ_TWO_MSGS, '42\n'),
            (emit_xq('p"q\\r\n__INSERT_TABLE__\n').replace(D, 'X'), 'p"q\\r\nX\n'),
        ],
        [
            'function helper(): void { console.log("no main"); }\n',
            'function main(): void { receive { x => console.log(x), } }\n',
            'function main(): void { console.log("unterminated); }\n',
        ],
    ),
    'vero82035': (
        'Vero',
        'Conceptual language with run blocks, implicit multiplication, namespaces, enums, Instance properties, and overload / CPython WASI',
        'https://github.com/jjophoven/Vero',
        [
            (_VERO_RUN_IMPLICIT, '35\n39\n'),
            (_VERO_NS_ENUM, 'Color.BLUE\n42\n'),
            (_VERO_INSTANCE_OVERLOAD, 'cleon\n4\n'),
            (emit_vero('v"w\\x\n__INSERT_TABLE__\n').replace(D, 'V'), 'v"w\\x\nV\n'),
        ],
        [
            'run nonexistent\n',
            'print(unknown_ident)\n',
            '""" unclosed comment\nprint("x")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82035a.py', k], tests, ref)
