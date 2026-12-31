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


def _escape_scriny_double(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        else:
            out.append(c)
    return ''.join(out)


def _escape_c_single(s):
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


# --- Wrappers ---

def emit_katascript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'katascript84046')


def emit_utah(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Utah wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'console.log("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'utah84046')


def emit_cpound(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'check this out: "' + _escape_c_double(left) + D + _escape_c_double(right) + '"!\n'
    return _make_source(raw, prog, 'cpound84046')


def emit_alanc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'procedure main() : int\n'
        '{\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'alanc84046')


def emit_goof(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" 1 1 syscall3 drop\n'
    return _make_source(raw, prog, 'goof84046')


def emit_scriny(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Scriny wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_scriny_double(left) + D + _escape_scriny_double(right) + '");\n'
    return _make_source(raw, prog, 'scriny84046')


def emit_gear(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Gear Lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "start\n    print '" + _escape_c_single(left) + D + _escape_c_single(right) + "';\nend\n"
    return _make_source(raw, prog, 'gear84046')


wrap = {
    'katascript84046': emit_katascript,
    'utah84046': emit_utah,
    'cpound84046': emit_cpound,
    'alanc84046': emit_alanc,
    'goof84046': emit_goof,
    'scriny84046': emit_scriny,
    'gear84046': emit_gear,
}


# --- Positive controls & negative checks ---

_KS_CTRL_1 = """\
// Multiple inheritance class test from spec
class xx {
    var x;
    func xx(_x) { x = _x; }
    func add(_x, _y) { x += _x; y += _y; }
}
class yy {
    var y;
    func yy(_y) { y = _y; }
    func sqr() { return x * y; }
}
class prexy -> xx, yy {
    func prexy(_x, _y) { x = _x; y = _y; }
}
class xy -> prexy {
    func xy(_x, _y) { x = _x; y = _y; }
}
var a = xy(4, 5.0);
var b = copy(a);
b.add("a", "b");
print(a.sqr(), ":");
a.add(4, 5);
print(a.sqr(), ":", b.x, ",", b.y);
print();
"""

_KS_CTRL_2 = """\
func fizz(n) {
    if (n % 15 == 0) {
        return "FB";
    } else if (n % 3 == 0) {
        return "F";
    } else if (n % 5 == 0) {
        return "B";
    }
    return n;
}
var xs = range(1, 6).map(fizz);
foreach (r; xs) {
    print(r, " ");
}
print();
"""

_KS_CTRL_3 = """\
func fib(n) {
    if (n < 2) { return n; }
    return fib(n - 1) + fib(n - 2);
}
var arr = array(10, "skip", 20, 30);
var d = dictionary();
d["k"] = fib(7);
print(length(arr), "|", arr[1], "|", d["k"], "|", fold(arr, func_add, 0));
"""

_KS_CTRL_3_FIXED = """\
func add2(a, b) { return a + b; }
func fib(n) {
    if (n < 2) { return n; }
    return fib(n - 1) + fib(n - 2);
}
var arr = array(10, "skip", 20, 30);
var d = dictionary();
d["k"] = fib(7);
print(length(arr), "|", arr[1], "|", d["k"], "|", fold(arr, add2, 0));
print();
"""

_KS_CTRL_4 = """\
var total = 0;
for (var i = 1; i <= 5; i++) {
    total += i;
}
var s = "hello" == ["h", "e", "l", "l", "o"];
print(total, ":", s, ":", typeof(vec3(1, 2, 3)));
print();
"""

_UTAH_CTRL_1 = """\
const appName: string = "Utah";
function traceDefer(flag: boolean): string {
    defer console.log("defer-last");
    defer console.log("defer-first");
    if (flag) {
        return "early";
    }
    return "normal";
}
let res: string = traceDefer(true);
console.log(`${appName}:${res}`);
"""

_UTAH_CTRL_2 = """\
let fruits: string[] = string.split("pear,apple,fig", ",");
let sorted: string[] = array.sort(fruits, "asc");
console.log(array.join(sorted, "|"));
for (let f: string in sorted) {
    if (f == "fig") {
        console.log("found-fig");
        break;
    }
}
"""

_UTAH_CTRL_3 = """\
let day: string = "Saturday";
let kind: string = "";
switch (day) {
    case "Monday":
    case "Friday":
        kind = "Weekday";
        break;
    case "Saturday":
    case "Sunday":
        kind = "Weekend";
        break;
    default:
        kind = "Other";
        break;
}
try {
    console.log(kind);
    exit(2);
    console.log("unreachable");
} catch {
    console.log("caught");
}
"""

_UTAH_CTRL_4 = """\
let sum: number = 0;
for (let i: number = 1; i <= 4; i++) {
    sum += i * i;
}
let merged: number[] = array.merge([1, 2], [3]);
console.log(`${sum}:${array.length(merged)}:${array.contains(merged, 2)}`);
"""

_CPOUND_CTRL_1 = """\
var var var int a = 1!
var var var int a = 2!!
var var var int a = 3!!
check this out: a, "\\n"!
"""

_CPOUND_CTRL_2 = """\
function hasReversed() const bool {
    yoink false
    yoink true
}
check this out: hasReversed()
reverse
"""

_CPOUND_CTRL_3 = """\
var int x = 10
evaluate int doubled = x * 2
check this out: doubled, ","
x = 15
check this out: doubled, ","
check this out: 7 / 0, "\\n"
"""

_CPOUND_CTRL_4 = """\
cti addOne(reference var int n) {
    n += 1
}
var int v = 5
reference var int r = v
addOne(r)
timeline begin v
check this out: v, ",", future v, ",", r ==== v, ",", ;false, "\\n"
"""

_ALANC_CTRL_1 = """\
#define BASE 2
function pow_mul(int a, float b) : float {
    if (a) {
        return pow_mul(a - 1, b) * b;
    }
    return b;
}
procedure main() : int {
    print(pow_mul(BASE, 3.0), "\\n");
    return EXIT_SUCCESS;
}
"""

_ALANC_CTRL_2 = """\
procedure check_flag(float inp) : void {
    bool b1 = true;
    bool b2 = false;
    if (b1 == b2) {
        print("eq");
    } else {
        b1 -> (bool) inp;
        print("cast:", b1, "\\n");
        return;
    }
}
procedure main() : int {
    check_flag(0.0);
    return 0;
}
"""

_ALANC_CTRL_3 = """\
function fib(int n) : int {
    if (n < 2) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}
procedure main() : int {
    int i = 0;
    while (i < 5) {
        print(fib(i + 2), " ");
        i = i + 1;
    }
    print("\\n");
    return 0;
}
"""

_GOOF_CTRL_1 = """\
proc mean int int -- int --
    + 2 divmod drop ret
end
10 30 mean dump
"""

_GOOF_CTRL_2 = """\
memory buf 8 end
buf 65 .
buf 66 1 + .
buf , dump
0
while dup 3 < do
    dup dump
    1 +
end
drop
"""

_GOOF_CTRL_3 = """\
42 41
if 2dup > do
    "gt\\n" 1 1 syscall3 drop
elif 2dup = do
    "eq\\n" 1 1 syscall3 drop
else
    "lt\\n" 1 1 syscall3 drop
end
drop drop
"""

_SCRINY_CTRL_1 = """\
/* Missing scores count as zero. */
scores = {"Ada": 4, "Lin": 3, "Jo": null};
total = 0;
for (name in scores) {
    total += scores[name] ?? 0;
}
return "Total = ${total}";
"""

_SCRINY_CTRL_2 = """\
xs = [10, 20, 30];
delete xs[0];
xs[1] = 40;
print(join(xs, "-"));
print(2^3^2);
"""

_SCRINY_CTRL_3 = """\
n = 0;
while (true) {
    n += 1;
    if (n == 7) {
        break;
    }
}
print("n=${n},fact=${factorial(5)},g=${gcd(48, 18)}");
"""

_GEAR_CTRL_1 = """\
start
    struct Person {
        name string;
        age int;
        greet function void (string prefix) {
            print prefix + name;
        }
    }
    let Person p = Person {
        name = 'Ada',
        age = 36
    };
    p.greet('Hi ');
    print p.age;
end
"""

_GEAR_CTRL_2 = """\
start
    function int fact(int n) {
        if (n <= 1) {
            return 1;
        }
        return n * fact(n - 1);
    }
    let int f = fact(5);
    print f;
end
"""

_GEAR_CTRL_3 = """\
start
    let int count = 3;
    while (count > 0) {
        if (count == 2) {
            print 'two';
        } else {
            print count;
        }
        count = count - 1;
    }
end
"""


SPECS = {
    'katascript84046': (
        'KataScript',
        'KataScript dynamic scripting language (var/func/class->inheritance/if-else/for/foreach/arrays-lists-dicts-vec3/print) / CPython WASI',
        'https://github.com/brwhale/KataScript',
        [
            (_KS_CTRL_1, '20.000000:80.000000:4a,5.000000b\n'),
            (_KS_CTRL_2, '1 2 F 4 B F \n'),
            (_KS_CTRL_3_FIXED, '3|20|13|60\n'),
            (_KS_CTRL_4, '15:1:vec3\n'),
        ],
        [
            'var j = "7"; print(j > 5);\n',
            'var a = array([1, 2], [3, 4]);\n',
            'if (0) else badtok if (1) {}\n',
        ],
    ),
    'utah84046': (
        'utah',
        'Utah strongly-typed TypeScript-inspired .shx language (const/let/function/switch/defer/try-catch/typed arrays/console.log) / CPython WASI',
        'https://github.com/polatengin/utah',
        [
            (_UTAH_CTRL_1, 'defer-first\ndefer-last\nUtah:early\n'),
            (_UTAH_CTRL_2, 'apple|fig|pear\nfound-fig\n'),
            (_UTAH_CTRL_3, 'Weekend\ncaught\n'),
            (_UTAH_CTRL_4, '30:3:true\n'),
        ],
        [
            'const x: number = 1;\nx = 2;\n',
            'let s: string = 42;\n',
            'defer console.log("outside");\n',
        ],
    ),
    'cpound84046': (
        'CPound-language',
        'CPound DreamBerd-inspired language (3-part var-const/! priority/; not/function subsequences/yoink/ref/evaluate/timeline/reverse/check this out) / CPython WASI',
        'https://github.com/4o4hasfound/CPound-language',
        [
            (_CPOUND_CTRL_1, '2\n'),
            (_CPOUND_CTRL_2, '01'),
            (_CPOUND_CTRL_3, '20,30,0\n'),
            (_CPOUND_CTRL_4, '5,6,1,1\n'),
        ],
        [
            'const const const int a = 1!\na = 2!\n',
            'var const const int b = 1!\nreference var var var int r = b!\n',
            'check this out: missing_var!\n',
        ],
    ),
    'alanc84046': (
        'alanc',
        'AlanC statically-typed imperative language (#define/function/procedure/main/if-else/while/-> cast/print) / CPython WASI',
        'https://github.com/ahmetozdemirrr/alanc',
        [
            (_ALANC_CTRL_1, '27.0\n'),
            (_ALANC_CTRL_2, 'cast:false\n'),
            (_ALANC_CTRL_3, '1 2 3 5 8 \n'),
        ],
        [
            'procedure helper() : void { print("hi"); }\n',
            'procedure main() : int { int x = "bad"; return 0; }\n',
            'procedure main() : int { print(undeclared); return 0; }\n',
        ],
    ),
    'goof84046': (
        'goof',
        'Goof statically-type-checked stack-based concatenative language (dup/swap/divmod/if-elif-else/while/memory/proc-ret/syscall3) / CPython WASI',
        'https://github.com/sneaky-potato/goof',
        [
            (_GOOF_CTRL_1, '20\n'),
            (_GOOF_CTRL_2, '67\n0\n1\n2\n'),
            (_GOOF_CTRL_3, 'gt\n'),
        ],
        [
            '10 +\n',
            'proc bad int -- int -- + ret end\n',
            'if 1 do 2 dump end\n',
        ],
    ),
    'scriny84046': (
        'Scriny',
        'Scriny tiny scripting language (list/map/null-coalescing ??/delete/if-else/for-in/while-break/${...} interpolation/print) / CPython WASI',
        'https://github.com/Skyost/Scriny',
        [
            (_SCRINY_CTRL_1, 'Total = 7\n'),
            (_SCRINY_CTRL_2, '20-40\n512\n'),
            (_SCRINY_CTRL_3, 'n=7,fact=120,g=6\n'),
        ],
        [
            'a = 10; delete a; return a + 1;\n',
            'b = 2 + ;\n',
            'print(unknown_ident);\n',
        ],
    ),
    'gear84046': (
        'gear-lang',
        'Gear Lang strongly-typed imperative language (start-end/let type/function/struct/if-else/while/single-quoted strings/print) / CPython WASI',
        'https://github.com/NaveenDanj/gear-lang',
        [
            (_GEAR_CTRL_1, 'Hi Ada\n36\n'),
            (_GEAR_CTRL_2, '120\n'),
            (_GEAR_CTRL_3, '3\ntwo\n1\n'),
        ],
        [
            "print 'missing start';\n",
            "start\n    let int x = 'wrong';\nend\n",
            'start\n    print missing;\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84046a.py', k], tests, ref)
