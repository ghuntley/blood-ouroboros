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


def _escape_c_double(s, esc_hash=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif esc_hash and c == '#':
            out.append('\\#')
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


def _emit_line_calls(raw, prefix, suffix, line_fmt, k, esc_hash=False):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError(f'{k} wrapper requires trailing LF')
    parts = [prefix] if prefix else []
    for ln in raw[:-1].split('\n'):
        if D in ln:
            left, right = ln.split(D)
            esc_ln = _escape_c_double(left, esc_hash=esc_hash) + D + _escape_c_double(right, esc_hash=esc_hash)
        else:
            esc_ln = _escape_c_double(ln, esc_hash=esc_hash)
        parts.append(line_fmt.format(esc_ln))
    if suffix:
        parts.append(suffix)
    return _make_source(raw, ''.join(parts), k)


def emit_stark(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern fn printf(*i8 ...) -> (i32);\n'
        'c"'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '" c"%s" printf(2) drop\n'
    )
    return _make_source(raw, prog, 'stark84035')


def emit_bashsharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        "printf '%s' '"
        + left.replace("'", "'\\''")
        + D
        + right.replace("'", "'\\''")
        + "'\n"
    )
    return _make_source(raw, prog, 'bashsharp84035')


def emit_jswt(raw):
    return _emit_line_calls(
        raw,
        'export function main(): i32 {\n',
        '  return 0;\n}\n',
        '  println("{}");\n',
        'jswt84035',
    )


def emit_havel(raw):
    return _emit_line_calls(raw, '', '', 'print("{}")\n', 'havel84035')


def emit_tyra(raw):
    return _emit_line_calls(
        raw,
        'fn main() -> Unit\n',
        'end\n',
        '  println("{}")\n',
        'tyra84035',
        esc_hash=True,
    )


def emit_devlipi(raw):
    return _emit_line_calls(raw, '', '', 'prakashan "{}";\n', 'devlipi84035')


wrap = {
    'stark84035': emit_stark,
    'bashsharp84035': emit_bashsharp,
    'jswt84035': emit_jswt,
    'havel84035': emit_havel,
    'tyra84035': emit_tyra,
    'devlipi84035': emit_devlipi,
}


# ---------------------------------------------------------------------------
# Positive & negative test suites
# ---------------------------------------------------------------------------

_STARK_WHILE = (
    'extern fn printf(*i8 ...) -> (i32);\n'
    '5\n'
    'while dup 0 != {\n'
    '    dup c"%d " printf(2) drop\n'
    '    1 -\n'
    '} drop\n'
    'c"\\n" printf drop\n'
)

_STARK_FN = (
    'extern fn printf(*i8 ...) -> (i32);\n'
    'fn double(i64) -> (i64) { dup + }\n'
    'fn square(i64) -> (i64) { dup * }\n'
    '6 double square c"%d\\n" printf(2) drop\n'
)

_STARK_EXTERN_IF = (
    'extern fn printf(*i8 ...) -> (i32);\n'
    'extern("strlen") fn string_length(*i8) -> (i32);\n'
    'c"stark-lang" string_length\n'
    'dup 10 == if {\n'
    '    c"len=%d\\n" printf(2) drop\n'
    '} else {\n'
    '    drop c"bad\\n" printf drop\n'
    '}\n'
)

_BSH_AGENTIC = (
    '@guard(effects: "read")\n'
    '@require(\'test -n "$1"\')\n'
    '@ensure(\'test "$1" != lie\')\n'
    'agentic function summarize() {\n'
    '    if [ "$1" = yield ]; then\n'
    '        yield\n'
    '        return 6\n'
    '    fi\n'
    '    echo "ok:$1"\n'
    '    return 0\n'
    '}\n'
    'agentic {\n'
    '    summarize good; echo "rc=$?"\n'
    '    summarize ""; echo "rc=$?"\n'
    '    summarize lie; echo "rc=$?"\n'
    '    summarize yield; echo "rc=$?"\n'
    '}\n'
)

_BSH_GO_PIPE = (
    'func addMul(a int, b int) int {\n'
    '    return (a + b) * 3\n'
    '}\n'
    'total=0\n'
    'for x in 1 2 3 4; do\n'
    '    total=$((total + x))\n'
    'done\n'
    'res=$(addMul "$total" 4)\n'
    'addMul $total 4 | tr 4 9\n'
)

_BSH_WHILE_TEST = (
    'n=4\n'
    'acc=1\n'
    'while [ $n -gt 1 ]; do\n'
    '    acc=$((acc * n))\n'
    '    n=$((n - 1))\n'
    'done\n'
    'printf "fact=%d\\n" "$acc"\n'
)

_JSWT_ARRAY = (
    'class Array {\n'
    '    length: i32;\n'
    '    capacity: i32;\n'
    '    data: i32;\n'
    '    constructor(capacity: i32) {\n'
    '        this.length = 0;\n'
    '        this.capacity = capacity;\n'
    '        this.data = malloc(capacity * 4);\n'
    '    }\n'
    '    set(index: i32, data: i32) {\n'
    '        i32Store(this.data + index * 4, data);\n'
    '    }\n'
    '    get(index: i32): i32 {\n'
    '        return i32Load(this.data + index * 4);\n'
    '    }\n'
    '}\n'
    'export function main(): i32 {\n'
    '    let arr = new Array(4);\n'
    '    arr.set(0, 10);\n'
    '    arr.set(1, 33);\n'
    '    println(arr.get(0) + arr.get(1));\n'
    '    return 0;\n'
    '}\n'
)

_JSWT_REC = (
    'function fib(n: i32): i32 {\n'
    '    if (n <= 1) {\n'
    '        return n;\n'
    '    }\n'
    '    return fib(n - 1) + fib(n - 2);\n'
    '}\n'
    'export function main(): i32 {\n'
    '    let sum: i32 = 0;\n'
    '    for (let i: i32 = 0; i < 6; i++) {\n'
    '        sum += fib(i);\n'
    '    }\n'
    '    println(sum);\n'
    '    return 0;\n'
    '}\n'
)

_JSWT_WHILE = (
    'export function main(): i32 {\n'
    '    let n: i32 = 5;\n'
    '    let acc: i32 = 1;\n'
    '    while (n > 1) {\n'
    '        acc = acc * n;\n'
    '        n = n - 1;\n'
    '    }\n'
    '    println("fact", acc);\n'
    '    return 0;\n'
    '}\n'
)

_HAVEL_STRUCT_TRAIT = (
    'trait Movable {\n'
    '    fn show()\n'
    '}\n'
    'struct Point {\n'
    '    x, y\n'
    '    fn init(x, y) { this.x = x; this.y = y }\n'
    '    fn move(dx, dy) { this.x += dx; this.y += dy }\n'
    '}\n'
    'impl Movable for Point {\n'
    '    fn show() { print(this.x + "," + this.y) }\n'
    '}\n'
    'let p = Point(10, 20)\n'
    'p.move(5, 7)\n'
    'p.show()\n'
)

_HAVEL_PIPE_LOOP = (
    'fn double(x) => x * 2\n'
    'fn addTen(x) => x + 10\n'
    'let sum = 0\n'
    'for i in 1..4 {\n'
    '    sum += i\n'
    '}\n'
    'repeat 2 {\n'
    '    sum += 1\n'
    '}\n'
    'print(sum | double | addTen)\n'
)

_HAVEL_CONFIG = (
    'const step = 2\n'
    'brightness {\n'
    '    step = num(step) / 10\n'
    '    current = 0.5\n'
    '}\n'
    'print(config.brightness.step)\n'
    'print(approx(0.1 + 0.2, 0.3))\n'
    'print(set_(1, 2, 2, 3))\n'
)

_TYRA_ADT = (
    'type Plan =\n'
    '  | Free\n'
    '  | Pro(seats: Int)\n'
    '  | Enterprise(seats: Int, discount: Int)\n'
    '\n'
    'fn monthly_cost(plan: Plan) -> Result<Int, String>\n'
    '  match plan\n'
    '  when Free\n'
    '    Ok(0)\n'
    '  when Pro(seats)\n'
    '    Ok(seats * 20)\n'
    '  when Enterprise(seats, discount)\n'
    '    if discount < 0 or discount > 100\n'
    '      Err("bad")\n'
    '    else\n'
    '      Ok(((seats * 15) * (100 - discount)) / 100)\n'
    '    end\n'
    '  end\n'
    'end\n'
    '\n'
    'fn main() -> Unit\n'
    '  let plans = [Plan.Free, Plan.Pro(seats: 5), Plan.Enterprise(seats: 50, discount: 20)]\n'
    '  for plan in plans\n'
    '    match monthly_cost(plan)\n'
    '    when Ok(cost)\n'
    '      println("$#{cost}/mo")\n'
    '    when Err(msg)\n'
    '      println("error: #{msg}")\n'
    '    end\n'
    '  end\n'
    'end\n'
)

_TYRA_VAL_TUPLE = (
    'value Point\n'
    '  x: Int\n'
    '  y: Int\n'
    'end\n'
    '\n'
    'fn bounds(a: Int, b: Int) -> (Int, Int)\n'
    '  if a < b\n'
    '    (a, b)\n'
    '  else\n'
    '    (b, a)\n'
    '  end\n'
    'end\n'
    '\n'
    'fn main() -> Unit\n'
    '  let p1 = Point(x: 3, y: 9)\n'
    '  let p2 = p1.copy(x: 12)\n'
    '  let (lo, hi) = bounds(p2.x, p2.y)\n'
    '  println("#{lo}..#{hi}")\n'
    'end\n'
)

_TYRA_RESULT_TRY = (
    'fn half_even(n: Int) -> Result<Int, String>\n'
    '  if (n % 2) != 0\n'
    '    Err("odd")\n'
    '  else\n'
    '    Ok(n / 2)\n'
    '  end\n'
    'end\n'
    '\n'
    'fn double_half(n: Int) -> Result<Int, String>\n'
    '  let h = half_even(n)?\n'
    '  Ok(h + 10)\n'
    'end\n'
    '\n'
    'fn main() -> Unit\n'
    '  for x in [3, 8, 12]\n'
    '    match double_half(x)\n'
    '    when Ok(v)\n'
    '      println(v)\n'
    '    when Err(e)\n'
    '      println(e)\n'
    '    end\n'
    '  end\n'
    'end\n'
)

_DEVLIPI_LOOP = (
    'kriya sankhya|b, c| => {\n'
    '  @a = 1;\n'
    '  yavat(a<=10){\n'
    '    prakashan a;\n'
    '    a = a + b + c;\n'
    '  };\n'
    '  yadi(a<10){\n'
    '    prakashan \'less than 10\';\n'
    '  } anyatha {\n'
    '    prakashan \'more than or equal to 10\';\n'
    '  };\n'
    '};\n'
    'sankhya|1,2|;\n'
)

_DEVLIPI_REC = (
    '-> recursive factorial in DevLipi <-\n'
    'kriya fact|n| => {\n'
    '  yadi(n <= 1){\n'
    '    pratyavartan 1;\n'
    '  } anyatha {\n'
    '    pratyavartan n * fact|n - 1|;\n'
    '  };\n'
    '};\n'
    '@res = fact|5|;\n'
    'prakashan "fact=" + res;\n'
)

_DEVLIPI_NESTED = (
    '@sum = 0;\n'
    '@i = 1;\n'
    'yavat(i <= 4){\n'
    '  @j = 1;\n'
    '  yavat(j <= i){\n'
    '    sum = sum + j;\n'
    '    j = j + 1;\n'
    '  };\n'
    '  i = i + 1;\n'
    '};\n'
    'prakashan sum;\n'
)

SPECS = {
    'stark84035': (
        'stark',
        'Strictly-typed stack-based compiled language with extern fn, fn, while, if/else, c-strings, and printf / CPython WASI',
        'https://github.com/funnyboy-roks/stark',
        [
            (_STARK_WHILE, '5 4 3 2 1 \n'),
            (_STARK_FN, '144\n'),
            (_STARK_EXTERN_IF, 'len=10\n'),
            (emit_stark('a"b%s\\c\n__INSERT_TABLE__\n').replace(D, 'S'), 'a"b%s\\c\nS\n'),
        ],
        [
            'drop\n',
            'c"unterminated printf drop\n',
            'fn bad(i64) -> (i64) { drop }\n1 bad\n',
        ],
    ),
    'bashsharp84035': (
        'bashsharp',
        'Bash# agentic language extending Bash 5.3 with @guard/@require/@ensure contracts, agentic blocks, and typed Go functions / CPython WASI',
        'https://github.com/bashsharp/bashsharp',
        [
            (_BSH_AGENTIC, 'ok:good\nrc=0\nrc=3\nrc=3\nrc=6\n'),
            (_BSH_GO_PIPE, '92\n'),
            (_BSH_WHILE_TEST, 'fact=24\n'),
            (emit_bashsharp("x'y\"$z\\w\n__INSERT_TABLE__\n").replace(D, 'B'), "x'y\"$z\\w\nB\n"),
        ],
        [
            'agentic function f() { echo x; }\nf\n',
            "printf '%s' 'unterminated\n",
            'if true; then echo missing_fi\n',
        ],
    ),
    'jswt84035': (
        'jswt',
        'Typed JavaScript/TypeScript-like WebAssembly language with classes, malloc/i32Store/i32Load, functions, and println / CPython WASI',
        'https://github.com/nishtahir/jswt',
        [
            (_JSWT_ARRAY, '43\n'),
            (_JSWT_REC, '12\n'),
            (_JSWT_WHILE, 'fact 120\n'),
            (emit_jswt('j"s\\w\n__INSERT_TABLE__\n').replace(D, 'J'), 'j"s\\w\nJ\n'),
        ],
        [
            'function helper(): i32 { return 1; }\n',
            'export function main(): i32 { let x: i32 = "str"; return 0; }\n',
            'export function main(): i32 { println("bad); return 0; }\n',
        ],
    ),
    'havel84035': (
        'Havel',
        'Desktop automation scripting language with let/const, struct/trait/impl, pipelines, config sections, and print / CPython WASI',
        'https://github.com/Halffd/Havel',
        [
            (_HAVEL_STRUCT_TRAIT, '15,27\n'),
            (_HAVEL_PIPE_LOOP, '34\n'),
            (_HAVEL_CONFIG, '0.2\ntrue\n[1, 2, 3]\n'),
            (emit_havel('h"a\\v\n__INSERT_TABLE__\n').replace(D, 'H'), 'h"a\\v\nH\n'),
        ],
        [
            'const x = 10\nx = 20\n',
            'print(missing_var)\n',
            'print("unterminated)\n',
        ],
    ),
    'tyra84035': (
        'tyra',
        'Statically-typed Ruby-flavored compiled language with ADTs, value types, exhaustive match, Result/?, and #{...} interpolation / CPython WASI',
        'https://github.com/tyra-lang/tyra',
        [
            (_TYRA_ADT, '$0/mo\n$100/mo\n$600/mo\n'),
            (_TYRA_VAL_TUPLE, '9..12\n'),
            (_TYRA_RESULT_TRY, 'odd\n14\n16\n'),
            (emit_tyra('t#{x}"y\\z\n__INSERT_TABLE__\n').replace(D, 'T'), 't#{x}"y\\z\nT\n'),
        ],
        [
            'type S = | A | B\nfn main() -> Unit\n  match S.A\n  when A println("a")\n  end\nend\n',
            'fn helper() -> Int 42 end\n',
            'fn main() -> Unit\n  if 1 println("x") end\nend\n',
        ],
    ),
    'devlipi84035': (
        'DevLipi',
        'Sanskrit-inspired interpreted language with kriya functions, @var, yavat loops, yadi/anyatha conditionals, and prakashan / CPython WASI',
        'https://github.com/mayurdhvajj/DevLipi',
        [
            (_DEVLIPI_LOOP, '1\n4\n7\n10\nmore than or equal to 10\n'),
            (_DEVLIPI_REC, 'fact=120\n'),
            (_DEVLIPI_NESTED, '20\n'),
            (emit_devlipi('d"e\\v\n__INSERT_TABLE__\n').replace(D, 'D'), 'd"e\\v\nD\n'),
        ],
        [
            '-> unclosed comment\nprakashan 1;\n',
            'prakashan unknown_var;\n',
            'missing_fn|1, 2|;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84035a.py', k], tests, ref)
