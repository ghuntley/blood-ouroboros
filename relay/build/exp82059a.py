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


def _escape_braced(s):
    return _escape_c_double(s).replace('{', '\\{').replace('}', '\\}')


def emit_agni(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Agni wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_braced(left) + D + _escape_braced(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'agni82059')


def emit_yy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('YY wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'yap("' + _escape_braced(left) + D + _escape_braced(right) + '")\n'
    return _make_source(raw, prog, 'yy82059')


def emit_monolisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'monolisp82059')


def emit_is2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'out string _ = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'is282059')


def emit_luc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LUC wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'luc82059')


def emit_rupy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RUPY wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'batawo("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'rupy82059')


wrap = {
    'agni82059': emit_agni,
    'yy82059': emit_yy,
    'monolisp82059': emit_monolisp,
    'is282059': emit_is2,
    'luc82059': emit_luc,
    'rupy82059': emit_rupy,
}


# --- Positive controls & negative checks ---

_AGNI_CTRL_1 = """\
type Quantity = Int where value >= 1 and value <= 1000

fn line_total(price_cents: Int, count: Quantity, discount_percent: Int) -> Int
    requires price_cents >= 0 and price_cents <= 1_000_000
    requires discount_percent >= 0 and discount_percent <= 100
    ensures result >= 0
    ensures result <= price_cents * count
{
    let gross = price_cents * count
    return gross - gross * discount_percent / 100
}

fn main() {
    print("total: {line_total(250, 4, 10)} cents")
}

test "ten percent off four items" {
    assert line_total(250, 4, 10) == 900
}
"""

_AGNI_CTRL_2 = """\
type Quantity = Int where value >= 1 and value <= 1000

record Order {
    item_id: Int json "itemId"
    quantity: Quantity
    note: Text?
}

fn read_order(body: Text) -> Result<Order, Text> {
    return from_json(body)
}

fn main() {
    let r = read_order("\\{\\"itemId\\":7,\\"quantity\\":2\\}")
    match r {
        Ok(ord) => {
            print(to_json(ord))
        }
        Err(e) => {
            print("err: {e}")
        }
    }
}
"""

_AGNI_CTRL_3 = """\
fn sum_list(nums: List<Int>) -> Int
    ensures result >= 0
{
    let acc = 0
    for n in nums {
        if n > 0 {
            acc = acc + n
        }
    }
    return acc
}

fn main() {
    let xs = [4, -2, 9, 5]
    print(sum_list(xs))
}
"""

_YY_CTRL_1 = """\
// closures, recursion, and string interpolation
new_adder := \\x {
    \\n { x + n }
}
factorial := \\n {
    yif n == 0 {
        1
    } yels {
        n * factorial(n - 1)
    }
}
add_two := new_adder(2)
yap("fact={factorial(5)} add={add_two(5)}")
"""

_YY_CTRL_2 = """\
// yall ranges, arrays with <<, hashmaps, and yoyo
sum := 0
yall 0..3 {
    sum += yt
}
arr := [1, 2, 3]
arr << 5
hm := %{ "name": "Yakub", "age": 2 }
i := 0
yoyo i < 4 {
    i += 1
}
yowl("{hm["name"]}:{sum}:{arr[3]}:{i}")
"""

_YY_CTRL_3 = """\
// yolo mode coercion and partial application
yolo {
    a := "tree" * 18
    b := "2" * 5
    c := [1, 2, 3] * 3
    add := \\x y { x + y }
    add11 := add + %{ "y": 11 }
    new_var = add11(6)
    yap("{a} {b} {c} {new_var}")
}
"""

_MONOLISP_CTRL_1 = """\
(setvar n 6)
(setvar a 0)
(setvar b 1)
(setvar tmp 0)
(for i (range 0 n)
  (print a "")
  (setvar tmp a)
  (setvar a (+ a b))
  (setvar b tmp)
)
(println)
"""

_MONOLISP_CTRL_2 = """\
(for i (range 1 16)
  (if (== (% i 3) 0) (print "Fizz"))
  (if (== (% i 5) 0) (print "Buzz"))
  (if (!= (* (% i 3) (% i 5)) 0) (print i))
  (println)
)
"""

_MONOLISP_CTRL_3 = """\
(setvar x (num "42"))
(setvar y (- 10))
(println (str (+ x y)) (* 3 4))
"""

_IS2_CTRL_1 = """\
int x = 3;
int y = 4;
out float dist = ((\\x\\ ** 2) + (\\y\\ ** 2)) ** 0.5;
"""

_IS2_CTRL_2 = """\
int currentId = 0;
class Example = <<
    int foo = 5;
    string bar;
    const int id;
    constructor[string baz] => {
        this.bar = \\baz\\;
        this.id = \\currentId\\;
        currentId += 1;
    };
    converter[string typ] => {
        if \\typ\\ == "string" return this.bar;
        if \\typ\\ == "int" return this.foo;
    };
    setFoo[int newFoo] => {
        this.foo = \\newFoo\\;
    };
    str => {
        return this.bar * this.foo;
    };
>>;
infer ex = new Example["ab"];
ex.setFoo[3];
out string label = (\\ex\\ -> string) + ":" + ex.str + ":" + (nameof Example);
"""

_IS2_CTRL_3 = """\
namespace MathOps {
    function fact[int n] {
        if \\n\\ <= 1 { return 1; };
        return \\n\\ * fact[\\n\\ - 1];
    };
};
out string msg = ("ok" when (MathOps#fact[5] == 120) otherwise "bad") + ":" + (12.5 ~> group -> string);
"""

_LUC_CTRL_1 = """\
create name = "world"
create function greet(who)
    return "hello " +# who
end
print(greet(name))
create xs = [10, 20, 30]
xs:append(40)
repeat v, i in xs do
    print(i, v)
end
"""

_LUC_CTRL_2 = """\
create cfg = {"width": 800, "height": 600}
print(cfg.width, len(cfg:keys()))
print(connect(function.add(2, 3)))
create preset page1()
    title: Shop 1/2
    color: 0x00ff00
end
create function add(a, b)
    return a + b
end
create p = connect(preset.page1())
print(p.title, page1.count())
"""

_LUC_CTRL_3 = """\
!strict
create hi = create.function( print("hi " +# ...) )
hi("luc")
create sum = 0
create i = 1
while i <= 5 do
    sum = sum + i
    i = i + 1
end
print(sum, math.factorial(6))
"""

_RUPY_CTRL_1 = """\
kaam checkEvenOrOdd(number) {
    agar (number % 2 == 0) {
        batawo(number, "even");
    } warna {
        batawo(number, "odd");
    }
}
checkEvenOrOdd(5);
checkEvenOrOdd(8);
"""

_RUPY_CTRL_2 = """\
kaam countAndSum(n) {
    le i = 1;
    le total = 0;
    jabtak (i <= n) {
        total += i;
        i++;
    }
    wapsi total;
}
batawo("sum:", countAndSum(10));
"""

_RUPY_CTRL_3 = """\
kaam classify(score) {
    agar (score >= 90) {
        wapsi "A";
    } warna agar (score >= 75) {
        wapsi "B";
    } warna {
        wapsi "C";
    }
}
le ok = sach;
agar (ok && !ghalat) {
    batawo(classify(82), classify(95));
}
"""


SPECS = {
    'agni82059': (
        'Agni',
        'Agni verified .NET language (type...where/fn/requires/ensures/test/record/match/from_json/to_json/print) / CPython WASI',
        'https://github.com/isureshsubramanian/Agni',
        [
            (_AGNI_CTRL_1, 'total: 900 cents\n'),
            (_AGNI_CTRL_2, '{"itemId":7,"quantity":2}\n'),
            (_AGNI_CTRL_3, '18\n'),
        ],
        [
            'fn broken(x: Int) -> Int\n    requires x > 0\n    ensures result >= 0\n{\n    return x - 10\n}\nfn main() {\n    print(broken(2))\n}\n',
            'fn main() {\n    let q = 1 / 0\n}\n',
        ],
    ),
    'yy82059': (
        'yy',
        'YeetYoink functional/imperative language (:=/yif-yels/yall/yoyo/\\...{}/yeet/closures/<</%{}/yolo/yap/yowl) / CPython WASI',
        'https://github.com/ArturMroz/yy',
        [
            (_YY_CTRL_1, 'fact=120 add=7\n'),
            (_YY_CTRL_2, 'YAKUB:6:5:4\n'),
            (_YY_CTRL_3, 'forest 10 [3, 6, 9] 17\n'),
        ],
        [
            'c := 8 * "string"\nyap(c)\n',
            'new_var = 5\n',
        ],
    ),
    'monolisp82059': (
        'monolisp',
        'Monolisp S-expression language (setvar/for-range/if/num/str/print/println/arithmetic/comparisons) / CPython WASI',
        'https://github.com/Supercolbat/monolisp',
        [
            (_MONOLISP_CTRL_1, '0 1 1 2 3 5 \n'),
            (_MONOLISP_CTRL_2, '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n'),
            (_MONOLISP_CTRL_3, '32 12\n'),
        ],
        [
            '(setvar x 1\n(println x)\n',
            '(println (/ 5 0))\n',
        ],
    ),
    'is282059': (
        'IS2',
        'IS2 Integrate Scripting Language (int/float/string/class/<<...>>/function/namespace#/in/out/\\var\\/when/->/~>) / CPython WASI',
        'https://github.com/LightningLaser8/IS2',
        [
            (_IS2_CTRL_1, 'dist = 5.0\n'),
            (_IS2_CTRL_2, 'label = ab:ababab:Example\n'),
            (_IS2_CTRL_3, 'msg = ok:[]\n'),
        ],
        [
            'out group g = 12.5 -> group;\n',
            'const int c = 10;\nc = 20;\nout int res = \\c\\;\n',
        ],
    ),
    'luc82059': (
        'luc',
        'LUC C99 Lua-inspired scripting language (create/preset/connect/repeat-in/+#/!=/0-based lists/dicts/print) / CPython WASI',
        'https://github.com/hsusulist/luc',
        [
            (_LUC_CTRL_1, 'hello world\n0 10\n1 20\n2 30\n3 40\n'),
            (_LUC_CTRL_2, '800 2\n5\nShop 1/2 2\n'),
            (_LUC_CTRL_3, 'hi luc\n15 720\n'),
        ],
        [
            'print("a" .. "b")\n',
            '!strict\nx = 10\n',
        ],
    ),
    'rupy82059': (
        'rupy',
        'RUPY Roman Urdu programming language (kaam/le/agar/warna/jabtak/wapsi/batawo/sach/ghalat) / CPython WASI',
        'https://github.com/S5SAJID/rupy',
        [
            (_RUPY_CTRL_1, '5 odd\n8 even\n'),
            (_RUPY_CTRL_2, 'sum: 55\n'),
            (_RUPY_CTRL_3, 'B A\n'),
        ],
        [
            'batawo(undeclared_var);\n',
            'le x = 10 / 0;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82059a.py', k], tests, ref)
