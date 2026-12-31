"""Module contract for exp820 lane 20: oxygen, RaidenScript, zore, pycustomscript, Tran, Ursla."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ exactly once'
    assert text.count(D) == 1, 'wrapped source must contain __INSERT_TABLE__ exactly once'
    assert text.isascii(), 'wrapped source must be pure ASCII'
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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


def emit_oxygen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Oxygen wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = 'print text "' + _esc_dq(left) + D + _esc_dq(right) + '"\n'
    return _make_source(raw, text, 'oxygen82020')


def emit_raidenscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RaidenScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = 'print("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
    return _make_source(raw, text, 'raidenscript82020')


def emit_zore(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zore wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = (
        'package main\n\n'
        'func main() {\n'
        '    println("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, text, 'zore82020')


def emit_pycustomscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = 'print("' + _esc_dq(left) + D + _esc_dq(right) + '", end="")\n'
    return _make_source(raw, text, 'pycustomscript82020')


def emit_tran(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = (
        'class TableEmitter\n'
        '    shared start()\n'
        '        console.write("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
    )
    return _make_source(raw, text, 'tran82020')


def _ursla_hex(n):
    h = format(n, 'x')
    return '+' + h if h[0] in 'abcdef' else h


def _ursla_emit_chunk(s):
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != '"':
            buf.append(ch)
        else:
            if buf:
                parts.append('out("' + ''.join(buf) + '")')
                buf = []
            parts.append(f'c({_ursla_hex(o)})')
    if buf:
        parts.append('out("' + ''.join(buf) + '")')
    return ' '.join(parts)


def emit_ursla(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    header = ':out{ $\\85 } :data{ $\\88 } :set{ $\\8c } :c(x){ :b:data(1) set(b,0,x) out(b) }'
    lpart = _ursla_emit_chunk(left)
    rpart = _ursla_emit_chunk(right)
    mid = f'out("{D}")'
    segs = [header]
    if lpart:
        segs.append(lpart)
    segs.append(mid)
    if rpart:
        segs.append(rpart)
    text = ' '.join(segs) + '\n'
    return _make_source(raw, text, 'ursla82020')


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
    'oxygen82020': emit_oxygen,
    'raidenscript82020': emit_raidenscript,
    'zore82020': emit_zore,
    'pycustomscript82020': emit_pycustomscript,
    'tran82020': emit_tran,
    'ursla82020': emit_ursla,
}

# --- Positive Controls ---

_OXYGEN_TASKS = (
    'use module threading\n'
    'print text "start"\n'
    'create atomic counter jobs with value 0\n'
    'define task worker with parameter wname\n'
    '    print text "run:" plus wname\n'
    '    sleep for 10 milliseconds\n'
    '    increment atomic counter jobs\n'
    'end task\n'
    'run task worker with "Alpha" in background as t1\n'
    'run task worker with "Beta" in background as t2\n'
    'wait for all background tasks to finish\n'
    'read atomic counter jobs into total\n'
    'print text "done=" plus total\n'
)

_OXYGEN_COUNTERS = (
    'use module threading\n'
    'create atomic counter a with value 10\n'
    'create atomic counter b with value 3\n'
    'define task bump with parameter delta\n'
    '    increment atomic counter a\n'
    '    increment atomic counter b\n'
    '    print text "bump:" plus delta\n'
    'end task\n'
    'run task bump with 1 in background as j1\n'
    'wait for all background tasks to finish\n'
    'read atomic counter a into va\n'
    'read atomic counter b into vb\n'
    'print text ("sum=" plus (va plus vb))\n'
)

_OXYGEN_PING = (
    'define task ping\n'
    '    print text "pong"\n'
    'end task\n'
    'run task ping in background as p\n'
    'wait for all background tasks to finish\n'
    'print text ("hi" plus "!")\n'
)

_RS_OOP = (
    'class Entity:\n'
    '    hp: int = 100\n'
    '    fn init(self, name):\n'
    '        self.name = name\n'
    '    fn hello(self) -> str:\n'
    '        return f"I am {self.name}"\n'
    'class Ship(Entity):\n'
    '    fn init(self, name, hp):\n'
    '        super.init(name)\n'
    '        self.hp = hp\n'
    '    fn hello(self) -> str:\n'
    '        return f"{super.hello()} ({self.hp} hp)"\n'
    'nums = [3, 1, 2]\n'
    'nums.push(4)\n'
    'total = nums.filter((x) => x > 1).map((x) => x * 2).reduce((a, b) => a + b, 0)\n'
    'print(Ship("Raiden", 100).hello(), total)\n'
)

_RS_FLOW = (
    'import std.math\n'
    'total = 0\n'
    'fn add(n):\n'
    '    outer total = total + n\n'
    'for i in 0 .. 5:\n'
    '    add(i)\n'
    'flag = "zero_truthy" if 0 else "falsy"\n'
    'print(flag, total, math.floor(math.sqrt(16)))\n'
)

_RS_ERR = (
    'class CreditErr(Error):\n'
    '    code: int = 7\n'
    'try:\n'
    '    throw CreditErr("short")\n'
    'catch e:\n'
    '    print(f"{e.message}:{e.code}")\n'
    'finally:\n'
    '    print("a,b,c".split(",").join("-").upper())\n'
)

_ZORE_STRUCT = (
    'package main\n'
    'type User struct {\n'
    '    Name string\n'
    '}\n'
    'func greet(u User) {\n'
    '    println("hello", u.Name)\n'
    '}\n'
    'func main() {\n'
    '    let user = User{\n'
    '        Name: "John",\n'
    '    }\n'
    '    greet(user)\n'
    '}\n'
)

_ZORE_ERR = (
    'package main\n'
    'func divmod(a int, b int) (int, error) {\n'
    '    if b == 0 {\n'
    '        return 0, error("zero")\n'
    '    }\n'
    '    return a / b, nil\n'
    '}\n'
    'func run() (int, error) {\n'
    '    let q = divmod(42, 5)?\n'
    '    return q + 10, nil\n'
    '}\n'
    'func main() {\n'
    '    (let v, var err) = run()\n'
    '    var xs = []int{10, 20}\n'
    '    push(xs, v)\n'
    '    println(len(xs), v, err)\n'
    '}\n'
)

_ZORE_METHOD = (
    'package main\n'
    'type Pair struct {\n'
    '    A int\n'
    '    B int\n'
    '}\n'
    'func (p Pair) sum() int {\n'
    '    return p.A + p.B\n'
    '}\n'
    'func main() {\n'
    '    let p = Pair{ A: 19, B: 23 }\n'
    '    let dbl = func(x int) int { return x * 2 }\n'
    '    let s = "abcdef"\n'
    '    println(dbl(p.sum()), s[1:4])\n'
    '}\n'
)

_PCS_DIST = (
    'def add(a, b):\n'
    '    return a + b\n'
    'def mul(a, b):\n'
    '    return a * b\n'
    'res = | 3, 4 -> add, mul;\n'
    'pairs = |> [1, 2], [10, 20] -> (x, y) => x + y;;\n'
    'print(res, pairs)\n'
)

_PCS_CAST = (
    'n = "42"::to<int>\n'
    'm = "8"::to<int>?.expect("Expected int")\n'
    'bad_cast = "abc"::to<int>?.unwrap_or(99)\n'
    'nums = list(<1..=5>)\n'
    'user = {"name": "Ada", "role": "Eng"}\n'
    '{name, role} = user\n'
    'print(n + m, bad_cast, nums[<1..=3>], name, role)\n'
)

_PCS_DERIVE = (
    '@Derive(| "items" -> Iter, Get, Set, Len;)\n'
    'class Bag:\n'
    '    def __init__(self, items):\n'
    '        self.items = items\n'
    'b = Bag([1, 2, 3, 4, 5])\n'
    'b[0] = 10\n'
    'evens = Iterator(b).filter((x) => x % 2 == 0;).map((x) => x * 3;).collect()\n'
    'print(len(b), evens)\n'
)

_TRAN_COUNTER = (
    'class Counter\n'
    '    number count\n'
    '    construct()\n'
    '        count = 0\n'
    '    shared start()\n'
    '        Counter c = new Counter()\n'
    '        loop 5\n'
    '            c.increment()\n'
    '        console.write(c.getCount(), "\\n")\n'
    '    increment()\n'
    '        count = count + 1\n'
    '    number getCount()\n'
    '        count\n'
)

_TRAN_IFACE = (
    '{ Tran interface + comment test }\n'
    'interface Greeter\n'
    '    string greet(string who)\n'
    'class Bot implements Greeter\n'
    '    string tag\n'
    '    construct(string t)\n'
    '        tag = t\n'
    '    string greet(string who)\n'
    '        if who == "Ada"\n'
    '            tag + ": hi " + who\n'
    '        else\n'
    '            tag + ": yo"\n'
    '    shared start()\n'
    '        Bot b = new Bot("T1")\n'
    '        console.write(b.greet("Ada"), "\\n")\n'
)

_TRAN_LOOP = (
    'class MathLoop\n'
    '    shared start()\n'
    '        number i = 1\n'
    '        number acc = 0\n'
    '        loop i <= 4\n'
    '            acc = acc + i * i\n'
    '            i = i + 1\n'
    '        character bang = \'!\'\n'
    '        console.write(acc, bang, "\\n")\n'
)

_URSLA_FIB = (
    ':out{ $\\85 }\n'
    ':array{ $\\89 }\n'
    ':set{ $\\8c }\n'
    ':fibonacci_number(n){\n'
    '  ?n=0{ $0 }\n'
    '  :a:0\n'
    '  :b:1\n'
    '  ?n>1{\n'
    '    :c:a+b\n'
    '    :a:b\n'
    '    :b:c\n'
    '    :n:n-1\n'
    '  }^\n'
    '  $b\n'
    '}\n'
    ':fibonacci_sequence(n){\n'
    '  :seq:array(n)\n'
    '  :i:0\n'
    '  ?i<n{\n'
    '    set(seq,i,fibonacci_number(i))\n'
    '    :i:i+1\n'
    '  }^\n'
    '  $seq\n'
    '}\n'
    'out(fibonacci_sequence(+a))\n'
)

_URSLA_HEX = (
    ':out{ $\\85 } :len{ $\\8a } :get{ $\\8b }\n'
    ':arr:,1,2,+f,+10\n'
    ':x:+ff\n'
    '?x=+ff&len(arr)=4{\n'
    '  out(x+get(arr,2))\n'
    '}:{\n'
    '  out(0)\n'
    '}\n'
)

_URSLA_TRY = (
    ':out{ $\\85 } :pack{ $\\86 } :unpack{ $\\87 }\n'
    '?{\n'
    '  !+2a\n'
    '}:{\n'
    '  !err\n'
    '  out(err)\n'
    '}\n'
    'out(pack(0,+5a,+f0))\n'
)

SPECS = {
    'oxygen82020': (
        'oxygen',
        'Natural-English-prose concurrent language (.o2) with tasks and atomic counters / CPython WASI',
        'https://github.com/fructose15/oxygen',
        [
            (_OXYGEN_TASKS, 'start\nrun:Alpha\nrun:Beta\ndone=2\n'),
            (_OXYGEN_COUNTERS, 'bump:1\nsum=15\n'),
            (_OXYGEN_PING, 'pong\nhi!\n'),
            (emit_oxygen('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'increment atomic counter missing\n',
            'run task missing with "x" in background as t1\n',
            'define task open\n    print text "hi"\n',
            'print text "unclosed\n',
        ],
    ),
    'raidenscript82020': (
        'RaidenScript',
        'Embeddable scripting language (.rai) with classes, traits, f-strings, lambdas and errors / CPython WASI',
        'https://github.com/RaidenTechnology/RaidenScript',
        [
            (_RS_OOP, 'I am Raiden (100 hp) 18\n'),
            (_RS_FLOW, 'zero_truthy 10 4\n'),
            (_RS_ERR, 'short:7\nA-B-C\n'),
            (emit_raidenscript('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'f = x => x + 1\n',
            'print(!true)\n',
            'class Empty:\n    pass\n',
            'throw Error("boom")\n',
        ],
    ),
    'zore82020': (
        'zore',
        'Ownership-based systems language (.ore) with structs, methods, error propagation and slices / CPython WASI',
        'https://github.com/maasdi/zore',
        [
            (_ZORE_STRUCT, 'hello John\n'),
            (_ZORE_ERR, '3 18 nil\n'),
            (_ZORE_METHOD, '84 bcd\n'),
            (emit_zore('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'package main\nfunc helper() { println(1) }\n',
            'package main\nfunc main() { let x = 1\n x = 2 }\n',
            'package main\nfunc main() { println(10 / 0) }\n',
            'package main\nfunc main() { println("unclosed) }\n',
        ],
    ),
    'pycustomscript82020': (
        'pycustomscript',
        'Custom scripting dialect with | distribution, ::to<T> casts, <a..b> ranges and => arrows / CPython WASI',
        'https://github.com/ishyv/pycustomscript',
        [
            (_PCS_DIST, '[7, 12] [[11, 22]]\n'),
            (_PCS_CAST, '50 99 [2, 3, 4] Ada Eng\n'),
            (_PCS_DERIVE, '5 [30, 6, 12]\n'),
            (emit_pycustomscript('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'n = "nope"::to<int>?.expect("Expected a number")\n',
            'f = (x) => x + 1\n',
            'r = | 1, 2 -> (a, b) => a + b;\n',
            'print("unclosed)\n',
        ],
    ),
    'tran82020': (
        'tran_language_interpeter',
        'Indentation-scoped OOP language (Tran) with interfaces, classes, loops and console.write / CPython WASI',
        'https://github.com/nathanialwm/tran_language_interpeter',
        [
            (_TRAN_COUNTER, '5\n'),
            (_TRAN_IFACE, 'T1: hi Ada\n'),
            (_TRAN_LOOP, '30!\n'),
            (emit_tran('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'class A\n    hello()\n        console.write("hi")\n',
            'interface I\n    ping()\nclass C implements I\n    shared start()\n        console.write("x")\n',
            'class A\n    shared start()\n        { unclosed\n',
            'class A\n    shared start()\n        console.write(1 / 0)\n',
        ],
    ),
    'ursla82020': (
        'ursla',
        'Hex-only minimal scripting language (Ursla) with \\80..\\8f opcodes, ?{}^ loops and out() / CPython WASI',
        'https://github.com/curtk6h/ursla',
        [
            (_URSLA_FIB, '[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]\n'),
            (_URSLA_HEX, '270\n'),
            (_URSLA_TRY, '42\n80\n'),
            (emit_ursla('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            ':out{ $\\85 } out(ff)\n',
            ':out{ $\\85 } out(1/0)\n',
            '!+1\n',
            ':f(x){ $x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82020a.py', k], tests, ref)
