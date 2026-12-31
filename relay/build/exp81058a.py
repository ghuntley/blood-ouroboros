D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_str(s, extra=None):
    left, right = s.split(D)

    def enc(part):
        out = []
        for ch in part:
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
            elif extra and ch in extra:
                out.append(extra[ch])
            elif o < 32 or o >= 127:
                out.append(f'\\x{o:02x}')
            else:
                out.append(ch)
        return ''.join(out)

    return enc(left) + D + enc(right)


def _emit_line_based(raw, k, header, line_fmt, footer, extra_escape=None):
    if not raw.endswith('\n'):
        raise ValueError(f'{k} wrapper requires trailing LF')
    body = raw[:-1]
    lines = body.split('\n')
    parts = [header]
    for ln in lines:
        if D in ln:
            enc = _escape_c_str(ln, extra_escape)
        else:
            enc = _escape_c_str(ln + D, extra_escape).replace(D, '')
        parts.append(line_fmt.format(enc))
    parts.append(footer)
    return _make_source(raw, ''.join(parts), k)


def emit_vok(raw):
    return _emit_line_based(
        raw,
        'vok81058',
        'function main(): void {\n',
        '  console.log("{}");\n',
        '}\n',
    )


def emit_brc(raw):
    enc = _escape_c_str(raw)
    text = f'@import B\n@ main fun -> u32\n  @B::String("{enc}").print()\n  ret 0\n;\n'
    return _make_source(raw, text, 'brc81058')


def emit_cvscode(raw):
    return _emit_line_based(
        raw,
        'cvscode81058',
        '',
        'print("{}");\n',
        '',
    )


def emit_kwork(raw):
    enc = _escape_c_str(raw)
    text = (
        'function main\n'
        f'  let adress s = "{enc}"\n'
        '  for i=0; @(s+i)!=0; i++\n'
        '  {\n'
        '    putc @(s+i)\n'
        '  }\n'
        'end\n'
    )
    return _make_source(raw, text, 'kwork81058')


def emit_godcode(raw):
    return _emit_line_based(
        raw,
        'godcode81058',
        'BEGIN CREATION\n  DEFINE RITE emit_table()\n',
        '    REVEAL("{}")\n',
        '  END RITE\n  INVOKE emit_table()\nEND CREATION\n',
        extra_escape={'{': '\\{', '}': '\\}'},
    )


def emit_aug(raw):
    enc = _escape_c_str(raw)
    text = f'print("{enc}");\n'
    return _make_source(raw, text, 'aug81058')


def emit_saqut(raw):
    return _emit_line_based(
        raw,
        'saqut81058',
        'int main() {\n',
        '  print("{}");\n',
        '  return 0;\n}\n',
    )


def emit_zeus(raw):
    return _emit_line_based(
        raw,
        'zeus81058',
        'fn main() : i32 {\n',
        '    println("{}");\n',
        '    return 0;\n}\n',
    )


def emit_fels(raw):
    return _emit_line_based(
        raw,
        'fels81058',
        '#import std.io.{ println };\nmain :: fn() -> i32 {\n',
        '    println("{}");\n',
        '    return 0;\n}\n',
        extra_escape={'{': '\\{', '}': '\\}'},
    )


wrap = {
    'vok81058': emit_vok,
    'brc81058': emit_brc,
    'cvscode81058': emit_cvscode,
    'kwork81058': emit_kwork,
    'godcode81058': emit_godcode,
    'aug81058': emit_aug,
    'saqut81058': emit_saqut,
    'zeus81058': emit_zeus,
    'fels81058': emit_fels,
}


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


# ============================================================================
# Controls & Negative Specs
# ============================================================================

_VOK_COW = (
    'type Counter = { hits: i64; };\n'
    'function merge(dst: mut Counter, src: Counter): i64 {\n'
    '    dst.hits += src.hits;\n'
    '    return dst.hits;\n'
    '}\n'
    'function bump_copy(c: Counter): i64 {\n'
    '    c.hits += 100;\n'
    '    return c.hits;\n'
    '}\n'
    'function main(): void {\n'
    '    let total: Counter = { hits: 1 };\n'
    '    const batch: Counter = { hits: 41 };\n'
    '    let copied: i64 = bump_copy(total);\n'
    '    console.log(`hits=${string(merge(total, batch))},copy=${string(copied)}`);\n'
    '}\n'
)

_VOK_FIB = (
    'function fib(n: i64): i64 {\n'
    '    if (n <= 1) { return n; }\n'
    '    return fib(n - 1) + fib(n - 2);\n'
    '}\n'
    'function main(): void {\n'
    '    let sum: i64 = 0;\n'
    '    let i: i64 = 0;\n'
    '    while (i < 8) {\n'
    '        sum += fib(i);\n'
    '        i += 1;\n'
    '    }\n'
    '    console.log(string(sum));\n'
    '}\n'
)

_VOK_LOOP = (
    'function main(): void {\n'
    '    let acc: i64 = 1;\n'
    '    let k: i64 = 2;\n'
    '    while (k <= 6) {\n'
    '        if (k % 2 == 0) { acc = acc * k; } else { acc = acc + k; }\n'
    '        k += 1;\n'
    '    }\n'
    '    console.log(acc);\n'
    '}\n'
)

_BRC_FACT = (
    '@import B\n'
    'fact fun: n u32 -> u32\n'
    '    if n <= 1\n'
    '        ret 1\n'
    '    ;\n'
    '    ret n * fact(n - 1)\n'
    ';\n'
    '@ main fun -> u32\n'
    '    @B::String("5!=").print()\n'
    '    @B::StringForU32(fact(5).u32).print()\n'
    '    @B::String::println()\n'
    '    ret 0\n'
    ';\n'
)

_BRC_REP_SWAP = (
    '@import B\n'
    '@ main fun -> u32\n'
    '    a u32 <- 10\n'
    '    b u32 <- 25\n'
    '    a <-> b\n'
    '    sum u32 <- 0\n'
    '    rep i u32, i < 5, i <- i + 1: sum <- sum + i\n'
    '    @B::StringForU32(a).print()\n'
    '    @B::String(":").print()\n'
    '    @B::StringForU32(b).print()\n'
    '    @B::String(":").print()\n'
    '    @B::StringForU32(sum).print()\n'
    '    @B::String::println()\n'
    '    ret 0\n'
    ';\n'
)

_BRC_BITTEST = (
    '@import B\n'
    '@ main fun -> u32\n'
    '    mask u32 <- 0b10110\n'
    '    rep i u32, i < 5, i <- i + 1\n'
    '        @B::StringForU32(mask &? i).print()\n'
    '    ;\n'
    '    @B::String::println()\n'
    '    ret 0\n'
    ';\n'
)

_CVS_ARITH = (
    'let x = 25;\n'
    'let y = 20;\n'
    'if (x + y == 45) {\n'
    '    print("Result was true.");\n'
    '}\n'
)

_CVS_WHILE_FN = (
    'fn gcd(a, b) {\n'
    '    while (b != 0) {\n'
    '        let t = a % b;\n'
    '        a = b;\n'
    '        b = t;\n'
    '    }\n'
    '    return a;\n'
    '}\n'
    'print(gcd(84, 30));\n'
)

_CVS_OBJ = (
    'const cfg = { base: 7, mul: 6 };\n'
    'let val = cfg.base * cfg.mul + 3;\n'
    'print("v=" + val);\n'
)

_KW_PRIMES = (
    'prototype word "is_prime" (word n)\n'
    'function word "is_prime" (word n)\n'
    '  if n < 2 { return 0 }\n'
    '  for d=2; d*d<=n; d++ {\n'
    '    if (n % d) == 0 { return 0 }\n'
    '  }\n'
    '  return 1\n'
    'end\n'
    'function main\n'
    '  let cnt = 0\n'
    '  for x=2; x<=30; x++ {\n'
    '    if CALL "is_prime"{x} == 1 {\n'
    '      cnt++\n'
    '    }\n'
    '  }\n'
    '  put cnt\n'
    '  putc 10\n'
    'end\n'
)

_KW_PTR = (
    'function main\n'
    '  let word arr = [4]\n'
    '  let arr[0] = 65\n'
    '  let arr[1] = 66\n'
    '  let arr[2] = 67\n'
    '  let arr[3] = 10\n'
    '  let p = #arr\n'
    '  for i=0; i<4; i++ {\n'
    '    putc arr[i]\n'
    '  }\n'
    'end\n'
)

_KW_SELF_DEREF = (
    'function main\n'
    '  let word x = 40\n'
    '  let adress px = #x\n'
    '  let @(px) = @(px) + 2\n'
    '  put x\n'
    '  putc 10\n'
    'end\n'
)

_GC_BLESSING = (
    'BEGIN CREATION\n'
    '  DECLARE INTENT "bring peace to the household" ON morning_blessing\n'
    '  DEFINE RITE morning_blessing()\n'
    '    REVEAL("peace upon this house")\n'
    '    DECLARE loaves AS 2 * 5\n'
    '    REVEAL("the oven holds {loaves} loaves")\n'
    '  END RITE\n'
    '  INVOKE morning_blessing()\n'
    'END CREATION\n'
)

_GC_LOOP = (
    'BEGIN CREATION\n'
    '  DECLARE acc AS 0\n'
    '  DECLARE i AS 1\n'
    '  WHILE i <= 5\n'
    '    SET acc TO acc + i * i\n'
    '    SET i TO i + 1\n'
    '  END WHILE\n'
    '  REVEAL("sumsq={acc}")\n'
    'END CREATION\n'
)

_GC_COND = (
    'BEGIN CREATION\n'
    '  DEFINE RITE max2(a, b)\n'
    '    IF a > b\n'
    '      RETURN a\n'
    '    ELSE\n'
    '      RETURN b\n'
    '    END IF\n'
    '  END RITE\n'
    '  DECLARE m AS INVOKE max2(19, 42)\n'
    '  REVEAL(m)\n'
    'END CREATION\n'
)

_AUG_QSORT = (
    'import std\n'
    'func quicksort(arr, low, high) {\n'
    '    if low < high {\n'
    '        var pivot_idx = floor((low + high) / 2)\n'
    '        swap(arr[pivot_idx], arr[high])\n'
    '        var pivot = arr[high]\n'
    '        var i = low - 1\n'
    '        for j in low:high {\n'
    '            if arr[j] < pivot {\n'
    '                i += 1\n'
    '                swap(arr[i], arr[j])\n'
    '            }\n'
    '        }\n'
    '        swap(arr[i + 1], arr[high])\n'
    '        pivot_idx = i + 1\n'
    '        quicksort(arr, low, pivot_idx - 1)\n'
    '        quicksort(arr, pivot_idx + 1, high)\n'
    '    }\n'
    '}\n'
    'var arr = [10, 3, 8, 4, 2]\n'
    'quicksort(arr, 0, length(arr) - 1)\n'
    'for k in 0:length(arr) {\n'
    '    print(arr[k], ",")\n'
    '}\n'
    'println("")\n'
)

_AUG_FIB = (
    'func fibonacci(n) {\n'
    '    var a = 0\n'
    '    var b = 1\n'
    '    var sum = 0\n'
    '    for i in 0:n {\n'
    '        a = b\n'
    '        b = sum\n'
    '        sum = a + b\n'
    '    }\n'
    '    return sum\n'
    '}\n'
    'println(fibonacci(10))\n'
)

_AUG_BITS = (
    'var x = 0x10 + 0b101\n'
    'if x ~= 20 and x > 18 {\n'
    '    println(x ^ 3)\n'
    '}\n'
)

_SQ_STRUCT_OPT = (
    'struct User {\n'
    '    name : string;\n'
    '    age : int;\n'
    '}\n'
    'int largest(items : int[]) {\n'
    '    let best : int = items[0];\n'
    '    for (const item : int in items) {\n'
    '        if (item > best) { best = item; }\n'
    '    }\n'
    '    return best;\n'
    '}\n'
    'int main() {\n'
    '    let ages : int[] = [36, 21, 44, 19];\n'
    '    print(largest(ages));\n'
    '    let fallback : opt<int> = null;\n'
    '    print(fallback ?? 99);\n'
    '    return 0;\n'
    '}\n'
)

_SQ_ERR_CATCH = (
    'Result<int> parseAge(text : string) {\n'
    '    let age : int = int.parse(text)?;\n'
    '    if (age < 0) {\n'
    '        return Error("age cannot be negative");\n'
    '    }\n'
    '    return age;\n'
    '}\n'
    'int main() {\n'
    '    let age : int = parseAge("-5") catch e {\n'
    '        print(e.message);\n'
    '        yield 0;\n'
    '    };\n'
    '    print(age);\n'
    '    return 0;\n'
    '}\n'
)

_SQ_LOOP = (
    'int main() {\n'
    '    let total : int = 0;\n'
    '    for (let i : int = 1; i <= 8; i += 1) {\n'
    '        total += i * i;\n'
    '    }\n'
    '    print(total);\n'
    '    return 0;\n'
    '}\n'
)

_ZEUS_MIN = (
    'fn min(a : i32, b : i32) : i32 {\n'
    '    if a < b {\n'
    '        return a;\n'
    '    } else {\n'
    '        return b;\n'
    '    }\n'
    '}\n'
    'fn main() : i32 {\n'
    '    let x : i32 = 17;\n'
    '    let y : i32 = 9;\n'
    '    println(min(x, y));\n'
    '    return 0;\n'
    '}\n'
)

_ZEUS_WHILE = (
    'fn main() : i32 {\n'
    '    let mut i : i32 = 1;\n'
    '    let mut acc : i32 = 0;\n'
    '    while i <= 6 {\n'
    '        acc = acc + i;\n'
    '        i = i + 1;\n'
    '    }\n'
    '    println(acc);\n'
    '    return 0;\n'
    '}\n'
)

_ZEUS_REC = (
    'fn fact(n : i32) : i32 {\n'
    '    if n <= 1 { return 1; }\n'
    '    return n * fact(n - 1);\n'
    '}\n'
    'fn main() : i32 {\n'
    '    println(fact(6));\n'
    '    return 0;\n'
    '}\n'
)

_FELS_ZONE = (
    '#import std.io.{ println };\n'
    'count_newlines :: fn(text: []const u8) -> usize {\n'
    '    zone scratch: Arena {\n'
    '        n: usize = 0;\n'
    '        for b in text {\n'
    '            if b == \'\\n\' { n += 1; }\n'
    '        }\n'
    '        return n;\n'
    '    }\n'
    '}\n'
    'main :: fn() -> i32 {\n'
    '    n := count_newlines("a\\nb\\nc\\n");\n'
    '    println("{n} lines");\n'
    '    return 0;\n'
    '}\n'
)

_FELS_FIB = (
    '#import std.io.{ println };\n'
    'fib :: fn(n: i32) -> i32 {\n'
    '    if n <= 1 { return n; }\n'
    '    return fib(n - 1) + fib(n - 2);\n'
    '}\n'
    'main :: fn() -> i32 {\n'
    '    r := fib(9);\n'
    '    println("fib={r}");\n'
    '    return 0;\n'
    '}\n'
)

_FELS_WHILE = (
    '#import std.io.{ println };\n'
    'main :: fn() -> i32 {\n'
    '    i: i32 = 1;\n'
    '    p: i32 = 1;\n'
    '    while i <= 5 {\n'
    '        p *= i;\n'
    '        i += 1;\n'
    '    }\n'
    '    println("{p}");\n'
    '    return 0;\n'
    '}\n'
)


SPECS = {
    'vok81058': (
        'vok',
        'Self-hosted LLVM language (.vok) with CoW values and mut aliasing checks / CPython WASI',
        'https://github.com/vok-sh/vok',
        [
            (_VOK_COW, 'hits=42,copy=101\n'),
            (_VOK_FIB, '33\n'),
            (_VOK_LOOP, '150\n'),
            (emit_vok('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'function main(): void { let x: i64 = 1; console.log(missing); }\n',
            'type C = { h: i64; }; function f(a: mut C, b: mut C): void {} function main(): void { let x: C = { h: 1 }; f(x, x); }\n',
            'function main(): void { const k: i64 = 1; k = 2; }\n',
            'function main(): void { let z: i64 = 1 / 0; }\n',
        ],
    ),
    'brc81058': (
        'bits-runner-builder',
        'Bits Runner Code (BRC) low-level systems language with semicolon blocks and rep loops / CPython WASI',
        'https://github.com/rafalgrodzinski/bits-runner-builder',
        [
            (_BRC_FACT, '5!=120\n'),
            (_BRC_REP_SWAP, '25:10:10\n'),
            (_BRC_BITTEST, '01101\n'),
            (emit_brc('x"y\\z\n__INSERT_TABLE__\n').replace(D, 'Q'), 'x"y\\z\nQ\n'),
        ],
        [
            '@import B\n@ main fun -> u32\n  @B::StringForU32(undefined_var).print()\n;\n',
            '@import B\nhelper fun -> u32\n  ret 1\n;\n',
            '@import B\n@ main fun -> u32\n  x u32 <- 10 / 0\n;\n',
        ],
    ),
    'cvscode81058': (
        'CVSCode',
        'TypeScript-like scripting language with let/const, objects, functions, and while loops / CPython WASI',
        'https://github.com/cvs0/CVSCode',
        [
            (_CVS_ARITH, 'Result was true.\n'),
            (_CVS_WHILE_FN, '6\n'),
            (_CVS_OBJ, 'v=45\n'),
            (emit_cvscode('p"q\\r\n__INSERT_TABLE__\n').replace(D, 'W'), 'p"q\\r\nW\n'),
        ],
        [
            'const a = 1; a = 2;\n',
            'print(not_defined);\n',
            'let x = 5 / 0;\n',
        ],
    ),
    'kwork81058': (
        'Kwork',
        'Kwork static-memory/pointer/Virtual-CPU language with CALL/putc/put / QuickJS WASI',
        'https://github.com/Kw0rker/Kwork',
        [
            (_KW_PRIMES, '10\n'),
            (_KW_PTR, 'ABC\n'),
            (_KW_SELF_DEREF, '42\n'),
            (emit_kwork('k"w\\r\n__INSERT_TABLE__\n').replace(D, 'M'), 'k"w\\r\nM\n'),
        ],
        [
            'function helper\n  return 1\nend\n',
            'function main\n  let x = 1 / 0\nend\n',
            'function main\n  put undefined_name\nend\n',
        ],
    ),
    'godcode81058': (
        'Godcode-engine',
        'God Code scripture-like intent language with BEGIN CREATION, RITE, and REVEAL / CPython WASI',
        'https://github.com/godcodeengine/Godcode-engine',
        [
            (_GC_BLESSING, 'peace upon this house\nthe oven holds 10 loaves\n'),
            (_GC_LOOP, 'sumsq=55\n'),
            (_GC_COND, '42\n'),
            (emit_godcode('g{c}"\\!\n__INSERT_TABLE__\n').replace(D, 'G'), 'g{c}"\\!\nG\n'),
        ],
        [
            'REVEAL("missing BEGIN CREATION")\n',
            'BEGIN CREATION\n  REVEAL("{unknown_var}")\nEND CREATION\n',
            'BEGIN CREATION\n  DECLARE x AS 1 / 0\nEND CREATION\n',
        ],
    ),
    'aug81058': (
        'aug',
        'Embeddable AUG scripting language with arrays, range-for loops, and ~= / CPython WASI',
        'https://github.com/138paulmiller/aug',
        [
            (_AUG_QSORT, '2,3,4,8,10,\n'),
            (_AUG_FIB, '55\n'),
            (_AUG_BITS, '22\n'),
            (emit_aug('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'A'), 'a"b\\c\nA\n'),
        ],
        [
            'println(undef_var)\n',
            'var x = 1 / 0\n',
            'var s = "unterminated\n',
        ],
    ),
    'saqut81058': (
        'saqut',
        'Statically typed systems language (saQut) with structs, Result<T>, and opt<T> / CPython WASI',
        'https://github.com/saqutlang/saqut',
        [
            (_SQ_STRUCT_OPT, '44\n99\n'),
            (_SQ_ERR_CATCH, 'age cannot be negative\n0\n'),
            (_SQ_LOOP, '204\n'),
            (emit_saqut('s"q\\t\n__INSERT_TABLE__\n').replace(D, 'S'), 's"q\\t\nS\n'),
        ],
        [
            'int helper() { return 1; }\n',
            'int main() { let x : int = missing; return 0; }\n',
            'int main() { let x : int = 5 / 0; return 0; }\n',
        ],
    ),
    'zeus81058': (
        'zeus-lang',
        'Compiled Zeus language with typed fn, immutable let, let mut, and println / CPython WASI',
        'https://github.com/zeus-language/zeus-lang',
        [
            (_ZEUS_MIN, '9\n'),
            (_ZEUS_WHILE, '21\n'),
            (_ZEUS_REC, '720\n'),
            (emit_zeus('z"u\\s\n__INSERT_TABLE__\n').replace(D, 'U'), 'z"u\\s\nU\n'),
        ],
        [
            'fn main() : i32 { let x : i32 = 1; x = 2; return 0; }\n',
            'fn helper() : i32 { return 1; }\n',
            'fn main() : i32 { let x : i32 = 10 / 0; return 0; }\n',
        ],
    ),
    'fels81058': (
        'fels',
        'Zone-memory systems language (Fels) with lexical Arena escape checks and println / CPython WASI',
        'https://github.com/fels-lang/fels',
        [
            (_FELS_ZONE, '3 lines\n'),
            (_FELS_FIB, 'fib=34\n'),
            (_FELS_WHILE, '120\n'),
            (emit_fels('f{e}"\\l\n__INSERT_TABLE__\n').replace(D, 'F'), 'f{e}"\\l\nF\n'),
        ],
        [
            '#import std.io.{ println };\nleak :: fn() -> []const u8 { zone z: Arena { buf := "escaped"; return buf; } }\nmain :: fn() -> i32 { s := leak(); return 0; }\n',
            '#import std.io.{ println };\nmain :: fn() -> i32 { println("{missing}"); return 0; }\n',
            '#import std.io.{ println };\nmain :: fn() -> i32 { x := 1 / 0; return 0; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        if k == 'kwork81058':
            reg(k, 'qjs', ['--std', '--script', '/tools/exp81058a_kwork81058.js'], tests, ref)
        else:
            reg(k, 'python', ['-B', '/tools/exp81058a.py', k], tests, ref)
