D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_tetra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main() -> Int\n'
        'uses io:\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
    )
    return _make_source(raw, prog, 'tetra82024')


def emit_tekt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tekt println wrapper requires trailing LF')
    parts = raw[:-1].split('"')
    expr = ' + "\\"" + '.join('r"' + p + '"' for p in parts)
    prog = 'fn main()\n    println(' + expr + ')\n'
    return _make_source(raw, prog, 'tekt82024')


def emit_rukbat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rukbat print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'rukbat82024')


wrap = {
    'tetra82024': emit_tetra,
    'tekt82024': emit_tekt,
    'rukbat82024': emit_rukbat,
}


# --- Positive controls & negative checks ---

_TETRA_CTRL_1 = """\
func greeting() -> String:
    return "Hello from Tetra!\\n"

func main() -> Int
uses io:
    print(greeting())
    return 0
"""

_TETRA_CTRL_2 = """\
func double(x: Int) -> Int:
    return x * 2

func main() -> Int
uses io:
    let value: Int = double(21)
    print("value = ")
    print(value)
    print("\\n")
    return value
"""

_TETRA_CTRL_3 = """\
func fact(n: Int) -> Int:
    if n <= 1:
        return 1
    return n * fact(n - 1)

func main() -> Int
uses io:
    mut i: Int = 1
    mut acc: Int = 0
    while i <= 5:
        acc = acc + i
        i = i + 1
    print(fact(5))
    print(" ")
    print(acc)
    print("\\n")
    return 0
"""

_TEKT_CTRL_1 = """\
fn add(a: int, b: int) -> int => a + b

struct User
    name: string
    mut age: int = 0

enum Res<T, E>
    Ok(T)
    Err(E)

fn main()
    let u = User { name: "Ada", age: 10 }
    let u2 = User { ...u, age: add(u.age, 1) }
    let r = Res.Ok(u2.age)
    let msg = match r
        Ok(n) when n > 10 => "ok:{u2.name}:{n}"
        _ => "bad"
    println(msg)
"""

_TEKT_CTRL_2 = """\
fn check(x: int) -> int?
    guard x > 0 else return nil
    return some(x * 3)

fn sum_range() -> int
    mut total = 0
    defer println("done:{total}")
    for i in 1..=4
        if i == 2
            continue
        total += i
    return total

fn main()
    let s = sum_range()
    if let some(v) = check(s)
        println(if v > 20 then "big:{v}" else "small:{v}")
    else
        println("none")
"""

_TEKT_CTRL_3 = """\
fn double(x: int) -> int => x * 2

fn main()
    let items = [5, 12, 18, 3]
    let big = items.filter($0 > 10).map(x => x + 1)
    let total = big.reduce(0, (a, b) => a + b)
    let piped = total |> double
    println(r"raw:{}" + " " + "{big.join(",")}->{piped}")
"""

_RUKBAT_CTRL_1 = """\
fn greet(name: string) {
    print("Hello, " + name)
}

greet("Rukbat")
"""

_RUKBAT_CTRL_2 = """\
fn parse_bool_cell(row: csv.Row, col: string, rec_num: int): bool {
    return row[col] == "true" && rec_num > 0
}

kept: csv.Row[] = []
record_number := 1
rows := [
    { name: "alpha", enabled: "true", note: "" },
    { name: "beta", enabled: "false", note: "" },
    { name: "gamma", enabled: "true", note: "" }
]

for person in rows {
    record_number = record_number + 1
    if parse_bool_cell(person, "enabled", record_number) {
        kept.append(csv.set(person, "note", "checked"))
    }
}

print(str(kept.len()) + ":" + kept[0]["name"] + ":" + kept[1]["note"])
"""

_RUKBAT_CTRL_3 = """\
fn fib(n: int): int {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

i := 1
acc := 0
while i <= 4 {
    acc += i
    i += 1
}
print(str(fib(10)) + " " + str(acc))
"""


SPECS = {
    'tetra82024': (
        'Tetra_Language',
        'Tetra systems language (func/uses io/let/mut/if/while/return/print/Int/String) / CPython WASI',
        'https://github.com/BoSuY0/Tetra_Language',
        [
            (_TETRA_CTRL_1, 'Hello from Tetra!\n'),
            (_TETRA_CTRL_2, 'value = 42\n'),
            (_TETRA_CTRL_3, '120 15\n'),
        ],
        [
            'func helper() -> Int:\n    print("missing io effect\\n")\n    return 0\n\nfunc main() -> Int\nuses io:\n    return helper()\n',
            'func main() -> Int\nuses io:\n    let x: Int = 1\n    x = 2\n    return x\n',
        ],
    ),
    'tekt82024': (
        'Tekt',
        'Tekt v1.1 expression/indent/brace language (fn/struct/enum/match/guard/defer/lambdas/r"..."/println) / CPython WASI',
        'https://github.com/183600/Tekt',
        [
            (_TEKT_CTRL_1, 'ok:Ada:11\n'),
            (_TEKT_CTRL_2, 'done:8\nbig:24\n'),
            (_TEKT_CTRL_3, 'raw:{} 13,19->64\n'),
        ],
        [
            'fn main()\n    let x = 1\n    x = 2\n',
            'fn main()\n    assert 2 == 3\n',
        ],
    ),
    'rukbat82024': (
        'rukbat',
        'Rukbat statically-typed scripting language (:=, typed decls, fn, if/else, for..in, csv.set, print) / CPython WASI',
        'https://github.com/shuuuumai96/rukbat',
        [
            (_RUKBAT_CTRL_1, 'Hello, Rukbat\n'),
            (_RUKBAT_CTRL_2, '2:alpha:checked\n'),
            (_RUKBAT_CTRL_3, '55 10\n'),
        ],
        [
            'record_number := 1\nrecrod_number = 2\nprint(record_number)\n',
            'fn broken() {\n    print("unclosed")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82024a.py', k], tests, ref)
