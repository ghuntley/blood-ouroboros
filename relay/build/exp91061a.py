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


def _escape_single(s):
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
        + _escape_single(a)
        + tag
        + _escape_single(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_mellow(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('mellow-programming-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'mellow91061')


def emit_rivel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rivel-c wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() -> int {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'rivel91061')


def emit_puget(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('puget wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print '" + _escape_single(left) + D + _escape_single(right) + "';\n"
    return _make_source(raw, prog, 'puget91061')


wrap = {
    'mellow91061': emit_mellow,
    'rivel91061': emit_rivel,
    'puget91061': emit_puget,
}


_MELLOW_CTRL_1 = """\
# Clean `end` blocks - canonical quickstart
struct Vec2
    x: float
    y: float

    fn add(self, other: Vec2) -> Vec2
        return Vec2(self.x + other.x, self.y + other.y)
    end

    fn len_sq(self) -> float
        return self.x * self.x + self.y * self.y
    end
end

enum Mode
    Fast
    Safe
end

fn mode_code(mode: int) -> int
    match mode
        case Mode.Fast
            return 1
        case Mode.Safe
            return 2
        case _
            return 0
    end
end

fn sum_even_squares(limit: int) -> int
    let total: int = 0
    for i in 0..=limit
        if (i & 1) == 0
            total += i * i
        end
    end
    return total
end

const SCALE: float = 2.0
let a: Vec2 = Vec2(3.0, 4.0)
let b: Vec2 = Vec2(1.0, 2.0)
let energy: float = a.add(b).len_sq() * SCALE
let label: int = 1 if energy >= 100.0 else 0
print(energy, label, sum_even_squares(10), mode_code(Mode.Fast))
"""

_MELLOW_CTRL_2 = """\
fn make_adder(base: int)
    fn inner(x: int) -> int
        return base + x
    end
    return inner
end

let xs = [1, 2, 3, 4]
xs.push(5)
xs.push(6)
let total = xs.filter(fn(x): x % 2 == 0).map(fn(x): x * 10).sum()
let folded = xs.fold(1, fn(acc, x): acc + x)
print(make_adder(5)(10), total, folded, "  mellow  ".trim().upper())
"""

_MELLOW_CTRL_3 = """\
let acc = 0
for i in 1..10
    if i == 3
        continue
    elif i == 7
        break
    end
    acc += i
end
print(acc)

let n = 4
while n > 0
    n -= 1
end

try
    if n == 0
        raise "boom"
    end
catch err
    print("caught", err)
finally
    print("done")
end
"""

_MELLOW_CTRL_4 = """\
let subtotal = money("0.10", "THB")
let fee = money("0.20", "THB")
let total = money_add(subtotal, fee)
print(money_format(total))
let mask = (1 << 3) | (5 ^ 3)
let ok = (mask == 14) and not (3 in [1, 2])
print(mask, ok)
"""

_RIVEL_CTRL_1 = """\
class Point {
    x: float;
    y: float;

    func length(self) -> float {
        return sqrt(self.x * self.x + self.y * self.y);
    }
}

func main() -> int {
    p := Point(x: 3.0, y: 4.0);
    names: list[str] = [];
    for i in 0..3 {
        names.append(f"point {i}");
    }
    println(f"{p.length()} {names[1]} {len(names)}");
    return 0;
}
"""

_RIVEL_CTRL_2 = """\
class Pair {
    a: int;
    b: int;
}

func describe(x: int?) -> str {
    if x == null {
        return "missing";
    } else if x > 10 {
        return f"big:{x}";
    } else {
        return f"small:{x}";
    }
}

func main() -> int {
    p1 := Pair(a: 2, b: 5);
    p2 := Pair(a: 2, b: 5);
    maybe: int? = null;
    println(describe(maybe));
    maybe = 12;
    println(describe(maybe));
    println(f"eq={p1 == p2}");
    return 0;
}
"""

_RIVEL_CTRL_3 = """\
func main() -> int {
    acc := 0;
    for i in 1..10 {
        if i % 2 == 0 {
            continue;
        }
        if i > 7 {
            break;
        }
        acc = acc + i;
    }
    k := 20;
    steps := 0;
    while k > 1 {
        k = k / 3;
        steps = steps + 1;
    }
    println(f"{acc}:{k}:{steps}");
    return 0;
}
"""

_RIVEL_CTRL_4 = """\
func fib(n: int) -> int {
    if n < 2 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

func main() -> int {
    vals: list[int] = [fib(5), fib(6), fib(7)];
    println(f"{vals[0]},{vals[1]},{vals[2]}#{len(vals)}");
    return 0;
}
"""

_PUGET_CTRL_1 = """\
print + 2 * 3 4;
print + * 2 3 4;

let Foo class
{
    let init fun
    {
        let this.val 23
    };

    let inc fun
    {
        let this.val + this.val 1
    }

    let inc_by fun x
    {
        let this.val + this.val x
    }
};

let Bar class Foo
{
    let init fun
    {
        let this.val 34
    };

    let inc fun
    {
        let this.val + this.val 2
    }
};

let f new Foo;
f.inc;
print f.val;

let b new Bar;
b.inc;
b.inc_by 5;
print b.val;
"""

_PUGET_CTRL_2 = """\
let factorial fun x
{
    if = x 1
    {
        1
    }
    else
    {
        * x factorial - x 1
    }
};

let filter fun list predicate
{
    let ret [];
    for list fun item
    {
        if predicate item
        {
            ret.append item
        }
    };
    ret
};

let sum fun list
{
    let ret 0;
    for list fun item
    {
        let ret + ret item
    };
    ret
};

let range fun length
{
    let ret [];
    while < ret.size length
    {
        ret.append ret.size
    };
    ret
};

let euler_1_helper fun max
{
    sum filter range max fun n { or = 0 % n 3 = 0 % n 5 }
};

print factorial 4;
print euler_1_helper 20;
"""

_PUGET_CTRL_3 = """\
let filter fun list predicate
{
    let ret [];
    for list fun item
    {
        if predicate item
        {
            ret.append item
        }
    };
    ret
};

let sum fun list
{
    let ret 0;
    for list fun item
    {
        let ret + ret item
    };
    ret
};

let fibs_under fun max
{
    let ret [1, 1];
    while < (ret.get_at - ret.size 1) max
    {
        ret.append + (ret.get_at - ret.size 1) (ret.get_at - ret.size 2);
    };
    ret.pop;
    ret
};

let filter_even fun seq
{
    filter seq fun item { = 0 % item 2 }
};

let euler_2_helper fun max
{
    sum filter_even fibs_under max
};

print euler_2_helper 50;
"""

_PUGET_CTRL_4 = """\
let max fun items
{
    let ret null;
    for items fun item
    {
        if > item ret
        {
            let ret item
        }
    };
    ret
};

let map fun items mapping
{
    let ret [];
    for items fun item
    {
        ret.append mapping item
    };
    ret
};

let any fun items predicate
{
    let ret false;
    for items fun item
    {
        if predicate item
        {
            let ret true;
            break
        }
    };
    ret
};

print max [3, 9, 4, 2];
print map [1, 2, 3] fun x { * x 2 };
print any [1, 4, 7] fun x { = 0 % x 2 };
print 'done';
"""


SPECS = {
    'mellow91061': (
        'mellow-programming-language',
        'Mellow Programming Language (Clean end Edition: let/const/fn/struct/enum/match/try/for/closures/print) / CPython WASI',
        'https://github.com/seashyne/mellow-programming-language',
        [
            (_MELLOW_CTRL_1, '104 1 220 1\n'),
            (_MELLOW_CTRL_2, '15 120 22 MELLOW\n'),
            (_MELLOW_CTRL_3, '18\ncaught boom\ndone\n'),
            (_MELLOW_CTRL_4, 'THB 0.30\n14 true\n'),
        ],
        [
            'const X = 1\nX = 2\nprint(X)\n',
            'let x = 1 / 0\nprint(x)\n',
            'if true\nprint(1)\n',
        ],
    ),
    'rivel91061': (
        'rivel-c',
        'Rivel statically-typed compiled language (class/func/:=/optionals/f-strings/for-range/println) / CPython WASI',
        'https://github.com/Joel-Maldonado/rivel-c',
        [
            (_RIVEL_CTRL_1, '5.0 point 1 3\n'),
            (_RIVEL_CTRL_2, 'missing\nbig:12\neq=true\n'),
            (_RIVEL_CTRL_3, '16:0:3\n'),
            (_RIVEL_CTRL_4, '5,8,13#3\n'),
        ],
        [
            'func main() -> int {\n    total: int = "0";\n    return 0;\n}\n',
            'func main() -> int {\n    xs := [1, 2];\n    println(xs[5]);\n    return 0;\n}\n',
            'func helper() -> int { return 1; }\n',
        ],
    ),
    'puget91061': (
        'puget',
        'Puget prefix-notation curly-brace language (let/fun/class/inheritance/while/for/lists/print) / CPython WASI',
        'https://github.com/mtinkerhess/puget',
        [
            (_PUGET_CTRL_1, '14\n10\n24\n41\n'),
            (_PUGET_CTRL_2, '24\n78\n'),
            (_PUGET_CTRL_3, '44\n'),
            (_PUGET_CTRL_4, '9\n[2, 4, 6]\ntrue\ndone\n'),
        ],
        [
            'print + 1 missing_var;\n',
            'print / 5 0;\n',
            'let f fun x { * x x };\nf;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91061a.py', k], tests, ref)
