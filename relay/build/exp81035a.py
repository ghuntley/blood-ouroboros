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


def _escape_c_like(s, escape_dollar=False):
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
        elif escape_dollar and c == '$':
            out.append('\\$')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def emit_slangv2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('slang-v2 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'print("{_escape_c_like(left)}{D}{_escape_c_like(right)}")\n'
    return _make_source(raw, code, 'slangv281035')


def emit_keal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        fn = 'println'
    else:
        left, right = raw.split(D)
        fn = 'print'
    code = f'{fn}("{_escape_c_like(left, escape_dollar=True)}{D}{_escape_c_like(right, escape_dollar=True)}")\n'
    return _make_source(raw, code, 'keal81035')


def emit_critlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'Write("{_escape_c_like(left)}{D}{_escape_c_like(right)}");\n'
    return _make_source(raw, code, 'critlang81035')


_CAT_ALPHA = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'


def emit_asciicat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ascii-cat-language wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    if len(lines) > len(_CAT_ALPHA):
        raise ValueError(f'ascii-cat-language wrapper supports up to {len(_CAT_ALPHA)} lines, got {len(lines)}')
    parts = []
    for idx, line in enumerate(lines):
        parts.append(f'NAME {_CAT_ALPHA[idx]} $.$ {line}\n')
    parts.append('MAIN\n')
    for idx in range(len(lines)):
        ch = _CAT_ALPHA[idx]
        parts.append(
            ' /^_^\\ \n'
            '( e.e )\n'
            ' > v < \n'
            ' \\___/ \n'
            '   |   \n'
            ' /=_=\\ \n'
            '( $.$ )\n'
            ' > ^ < \n'
            f' \\_{ch}_/ \n'
        )
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'asciicat81035')


def emit_snask(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        code = (
            '@extern fun puts(s: Ptr) : I32\n'
            '\n'
            'fun main() : I32\n'
            f'    let msg: Ptr = "{_escape_c_like(left)}{D}{_escape_c_like(right)}"\n'
            '    puts(msg)\n'
            '    return 0\n'
        )
    else:
        left, right = raw.split(D)
        code = (
            '@extern fun putchar(c: I32) : I32\n'
            '\n'
            '@unsafe fun main() : I32\n'
            f'    let msg: Ptr = "{_escape_c_like(left)}{D}{_escape_c_like(right)}"\n'
            '    mut i: U64 = 0\n'
            '    while true\n'
            '        let b: U8 = @deref(@inttoptr(@ptrtoint(msg, U64) + i, U64), U8)\n'
            '        if b == 0\n'
            '            return 0\n'
            '        putchar(b)\n'
            '        i = i + 1\n'
            '    return 0\n'
        )
    return _make_source(raw, code, 'snask81035')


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
    'slangv281035': emit_slangv2,
    'keal81035': emit_keal,
    'critlang81035': emit_critlang,
    'asciicat81035': emit_asciicat,
    'snask81035': emit_snask,
}

# --- Positive Controls ---

_SLANG_FN = """
fn add(a, b) {
    a + b
}
fn run(f, a, b) {
    f(a, b)
}
fn square(a) {
    a * a
}
fn call_n_times(n, f, x) {
    if (n == 1) {
        f(x)
    } else {
        call_n_times(n - 1, f, f(x))
    }
}
print(run(add, 15, 20))
print(call_n_times(4, square, 2))
"""

_SLANG_MEMO = """
let arr = [0, 1]
for (let i = 2; i <= 9; i += 1) {
    push(arr, arr[i - 1] + arr[i - 2])
}
print(len(arr))
print(arr[9])
"""

_SLANG_SCOPE = """
let x = 5
{
    print(x)
    let x = "abc"
    print(x)
}
print(x)
"""

_SLANG_EULER = """
let sum = 0
let i = 0
while (i < 20) {
    if ((i % 3 == 0) || (i % 5 == 0)) {
        sum += i
    }
    i += 1
}
print(sum)
"""

_KEAL_CLASS = """
class Point(val x: Float, val y: Float) {
    func length(): Float { sqrt(this.x * this.x + this.y * this.y) }
    func toString(): String { "(${this.x}, ${this.y})" }
}
func firstLong(points: List<Point>, min: Float): Point? {
    for (p in points) {
        if (p.length() > min) { return p }
    }
    return null
}
val points = [Point(1.0, 1.0), Point(3.0, 4.0)]
val found = firstLong(points, 2.0)
println(when {
    found == null -> "nothing"
    else -> "${found} has length ${found.length()}"
})
"""

_KEAL_SEQ = """
val res = iterate(1, { it * 2 }).filter({ it > 4 }).take(3).toList()
val sum = res.fold(0, { acc, n -> acc + n })
println(sum)
"""

_KEAL_COMP_TRY = """
val tag = (3 <=> 9) ? "lt" : "eq" : "gt"
println(tag)
try {
    throw "boom"
} catch (e) {
    println("caught: " + e)
}
"""

_KEAL_LOGIC = """
record Pair(val a: Int, val b: Int)
func pick(x: Int): Int {
    return if (x > 5) x * 2
    return 0
}
val ok = ((true and true) xor false) and (Pair(1, 2) == Pair(1, 2))
unless (not ok) {
    println(pick(6) + (2 ** 3))
}
"""

_CRIT_WHILE_ELSE = """
num = 15;
while num < 10 {
    WriteLine(num);
    num = num + 1;
}
else {
    WriteLine("skipped");
}
until num == 17 {
    Write(num);
    Write(",");
    num = num + 1;
}
WriteLine("done");
"""

_CRIT_SIEVE = """
n = 2;
while n <= 15 {
    d = 2;
    prime = 1;
    while d * d <= n {
        if n % d == 0 {
            prime = 0;
        }
        d = d + 1;
    }
    if prime == 1 {
        Write(n + " ");
    }
    n = n + 1;
}
WriteLine("");
"""

_CRIT_DATA = """
arr = [10, 20];
Append(arr, 30);
d = {"k": len(arr)};
WriteLine(arr[2] + ":" + d["k"]);
"""

_CAT_INFIX = """
NAME A #.# 40
NAME B #.# 2

MAIN
           /^_^\\
          ( e.e )
           > v <
           \\___/
             |
 /\\_/\\     /^_^\\     /\\_/\\
( #.# )---( 0.0 )---( #.# )
 > ^ <     > + <     > ^ <
 \\_A_/     \\___/     \\_B_/
END
"""

_CAT_CATCH = """
NAME N #.# 10
NAME Z #.# 0
NAME S $.$ caught

MAIN
          /^_^\\
         ( e.e )
          > v <
          \\___/
            |
          /^_^\\
         ( ;_; )
          > ? <
          \\___/
            |
     +------+------+
     |             |
   /^_^\\         /=_=\\
  ( 0.0 )       ( $.$ )
   > / <         > ^ <
   \\___/         \\_S_/
     |
  +--+--+
  |     |
/=_=\\ /=_=\\
(#.#) (#.#)
>^<   >^<
"""

# Let's build a clean, valid 7-column ASCII cat factorial program!
_CAT_FACT = """
NAME Z #.# 1
NAME N #.# 6

COLONY F n
         /^_^\\
        ( ?.? )
         > ? <
         \\___/
           |
   +-------+-------+--------+
   |               |        |
 /^_^\\           /=_=\\    /^_^\\
( >.< )         ( #.# )  ( 0.0 )
 > < <           > ^ <    > * <
 \\___/           \\_Z_/    \\___/
   |                        |
 +-+-----+             +----+----+
 |       |             |         |
/=_=\\  /=_=\\         /=_=\\     /^_^\\
(#.#)  (#.#)         (#.#)    ( @.@ )
 >^<    >^<           >^<      > ! <
                       \\       \\_F_/
                                 |
                               /^_^\\
                              ( 0.0 )
                               > - <
                               \\___/
                                 |
                            +----+----+
                            |         |
                          /=_=\\     /=_=\\
                         ( #.# )   ( #.# )
                          > ^ <     > ^ <
                          \\_n_/     \\_Z_/
END

MAIN
  /^_^\\
 ( e.e )
  > v <
  \\___/
    |
  /^_^\\
 ( @.@ )
  > ! <
  \\_F_/
    |
  /=_=\\
 ( #.# )
  > ^ <
  \\_N_/
END
"""

_CAT_FACT_CLEAN = """
NAME Z #.# 1
NAME N #.# 6

COLONY F n
              /^_^\\
             ( ?.? )
              > ? <
              \\___/
                |
    +-----------+-----------+
    |           |           |
  /^_^\\       /=_=\\       /^_^\\
 ( >.< )     ( #.# )     ( 0.0 )
  > < <       > ^ <       > * <
  \\___/       \\_Z_/       \\___/
    |                       |
 +--+-----+             +---+-----+
 |        |             |         |
 /=_=\\   /=_=\\        /=_=\\     /^_^\\
( #.# ) ( #.# )      ( #.# )   ( @.@ )
 > ^ <   > ^ <        > ^ <     > ! <
 \\_n_/   \\_Z_/        \\_n_/     \\_F_/
                                  |
                                /^_^\\
                               ( 0.0 )
                                > - <
                                \\___/
                                  |
                             +----+----+
                             |         |
                           /=_=\\     /=_=\\
                          ( #.# )   ( #.# )
                           > ^ <     > ^ <
                           \\_n_/     \\_Z_/
END

MAIN
  /^_^\\
 ( e.e )
  > v <
  \\___/
    |
  /^_^\\
 ( @.@ )
  > ! <
  \\_F_/
    |
  /=_=\\
 ( #.# )
  > ^ <
  \\_N_/
END
"""

_SNASK_ARITH = """
@extern fun putchar(c: I32) : I32

fun fib(n: I32) : I32
    if n <= 1
        return n
    return fib(n - 1) + fib(n - 2)

fun print_u32(v: I32)
    if v >= 10
        print_u32(v // 10)
    putchar(48 + (v % 10))

fun main() : I32
    let f: I32 = fib(9)
    let bits: I32 = (3 << 2) | 1
    if bits == 13
        print_u32(f + bits)
    else
        putchar(63)
    putchar(10)
    return 0
"""

_SNASK_STRUCT = """
@extern fun putchar(c: I32) : I32

struct Packet
    src: U32
    dst: U32
    len: U16

@unsafe fun main() : I32
    let info: U64 = sizeof(Packet) + alignof(Packet) + offsetof(Packet, len)
    @store(0x2000, info)
    let loaded: I32 = @deref(0x2000, I32)
    putchar(48 + (loaded // 10))
    putchar(48 + (loaded % 10))
    putchar(10)
    return 0
"""

_SNASK_RODATA = """
@extern fun putchar(c: I32) : I32

@unsafe fun kputs(s: Ptr)
    mut i: U64 = 0
    while true
        let ch: U8 = @deref(@inttoptr(@ptrtoint(s, U64) + i, U64), U8)
        if ch == 0
            return
        putchar(ch)
        i = i + 1

fun main() : I32
    let msg: Ptr = "Snask!"
    @unsafe
        kputs(msg)
    putchar(10)
    return 0
"""

# Fix _CAT_CATCH spacing (must be exact 7-col cats)
_CAT_CATCH_CLEAN = """
NAME N #.# 10
NAME Z #.# 0
NAME S $.$ caught

MAIN
         /^_^\\
        ( e.e )
         > v <
         \\___/
           |
         /^_^\\
        ( ;_; )
         > ? <
         \\___/
           |
     +-----+-----+
     |           |
   /^_^\\       /=_=\\
  ( 0.0 )     ( $.$ )
   > / <       > ^ <
   \\___/       \\_S_/
     |
  +--+-----+
  |        |
 /=_=\\   /=_=\\
( #.# ) ( #.# )
 > ^ <   > ^ <
 \\_N_/   \\_Z_/
END
"""

SPECS = {
    'slangv281035': (
        'slang-v2',
        'Treewalk scripting language with let, typechecked reassignment, arrays, and closures / CPython WASI',
        'https://github.com/mkhan45/slang-v2',
        [
            (_SLANG_FN, '35\n65536\n'),
            (_SLANG_MEMO, '10\n34\n'),
            (_SLANG_SCOPE, '5\nabc\n5\n'),
            (_SLANG_EULER, '78\n'),
        ],
        [
            'let x = 5\nx = "abc"\n',
            'print(nope)\n',
            'print("unterminated)\n',
        ],
    ),
    'keal81035': (
        'keal',
        'Statically-typed expression language with val/var, when, <=> Comp, and lazy seq / CPython WASI',
        'https://github.com/geneacta/keal',
        [
            (_KEAL_CLASS, '(3.0, 4.0) has length 5.0\n'),
            (_KEAL_SEQ, '56\n'),
            (_KEAL_COMP_TRY, 'lt\ncaught: boom\n'),
            (_KEAL_LOGIC, '20\n'),
        ],
        [
            'val x = true or false and true\n',
            'val x = 1\nx = 2\n',
            'proc p() { println(1) }\nval x = p()\n',
            'assert(false)\n',
        ],
    ),
    'critlang81035': (
        'CritLang',
        'Dynamic imperative language with while/until else-on-skip, arrays, dicts, and WriteLine / CPython WASI',
        'https://github.com/lucascompython/CritLang',
        [
            (_CRIT_WHILE_ELSE, 'skipped\n15,16,done\n'),
            (_CRIT_SIEVE, '2 3 5 7 11 13 \n'),
            (_CRIT_DATA, '30:3\n'),
        ],
        [
            'x = 5\n',
            'WriteLine(missing);\n',
            'x = 1 / 0;\n',
        ],
    ),
    'asciicat81035': (
        'ascii-cat-language',
        '2D ASCII-cat topological esolang with 7x4 posture-checked cats, infix ---, and | buses / CPython WASI',
        'https://github.com/Byt-wyze-technology/ascii-cat-language',
        [
            (_CAT_INFIX, '42\n'),
            (_CAT_CATCH_CLEAN, 'caught\n'),
            (_CAT_FACT_CLEAN, '720\n'),
        ],
        [
            'NAME A #.# 1\nMAIN\n /\\_/\\\n( 0.0 )\n > + <\n \\___/\n   |\n /=_=\\\n( #.# )\n > ^ <\n \\_A_/\nEND\n',
            'NAME A #.# 1\nNAME A #.# 2\nMAIN\nEND\n',
            'MAIN\n /\\_/\\\n( ;_; )\n > ! <\n \\___/\nEND\n',
        ],
    ),
    'snask81035': (
        'TheSnask',
        'Indentation-based baremetal systems language with @unsafe/@deref/@store and .rodata Ptr / CPython WASI',
        'https://github.com/rancidavi-dotcom/TheSnask',
        [
            (_SNASK_ARITH, '47\n'),
            (_SNASK_STRUCT, '24\n'),
            (_SNASK_RODATA, 'Snask!\n'),
        ],
        [
            'fun helper() : I32\n    return 0\n',
            'fun main() : I32\n    let x: I32 = 1\n    x = 2\n    return 0\n',
            'fun main() : I32\n    @store(0x1000, 1)\n    return 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81035a.py', k], tests, ref)
