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


def _escape_gaz_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '$':
            out.append('\\$')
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


def _escape_lychee_double(s):
    out = []
    for c in s:
        o = ord(c)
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


def emit_wasmin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'ext def log [T];\n'
        'fun main = log "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    )
    return _make_source(raw, prog, 'wasmin84024')


def emit_pyc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'pyc84024')


def emit_mindstone(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MindStone ptr wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'start --> {\n'
        '    ptr("' + _escape_c_double(left) + D + _escape_c_double(right) + '")!\n'
        '}\n'
    )
    return _make_source(raw, prog, 'mindstone84024')


def emit_gaz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GazLang echo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'echo "' + _escape_gaz_double(left) + D + _escape_gaz_double(right) + '";\n'
    return _make_source(raw, prog, 'gaz84024')


def emit_lychee(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() ! {\n'
        '    print("' + _escape_lychee_double(left) + D + _escape_lychee_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lychee84024')


wrap = {
    'wasmin84024': emit_wasmin,
    'pyc84024': emit_pyc,
    'mindstone84024': emit_mindstone,
    'gaz84024': emit_gaz,
    'lychee84024': emit_lychee,
}


# --- Positive controls & negative checks ---

_WASMIN_CTRL_1 = """\
ext def log [T];

def square [f64] f64;
fun square n = mul n n;

def pythagoras3 [f64, f64] f64;
fun pythagoras3 a b = square a > square b > add > sqrt;

pub def main [] i64;
fun main = (
    log (pythagoras3 3.0 4.0);
    log "\\n";
    log (mul 2 3 > add 1);
    log "\\n";
    0
);
"""

_WASMIN_CTRL_2 = """\
ext def log [T];

def fact [i64] i64;
fun fact n = if le n 1; 1 else mul n (sub n 1 > fact);

fun main = (
    mut counter = 0;
    mut total = 0;
    loop (
        (if gt counter 5; break)
        set total = add total counter;
        set counter = add counter 1;
    );
    log total;
    log ":";
    log (fact 5);
    log "\\n";
);
"""

_WASMIN_CTRL_3 = """\
ext def log [T];

let Person = {name string, age i32};

fun main = (
    def joe Person;
    mut joe = {name "Joe", age 35};
    set joe name = "Johan";
    set joe age = get joe age > add 1;
    let greeting = copy (get joe name);
    log greeting;
    log ":";
    log (get joe age);
    log "\\n";
);
"""

_WASMIN_CTRL_4 = """\
ext def log [T];

fun main = (
    let nums = [10 20 30];
    let last = size nums > sub 1 > get nums;
    let fallback = get-or-default nums 99 7;
    def buf array(i32)(4);
    mut buf = [];
    set buf 2 = 42;
    log last;
    log ",";
    log fallback;
    log ",";
    log (get buf 2);
    log "\\n";
);
"""

_PYC_CTRL_1 = """\
create_list(num){
    l = list();
    for(i=0; i<num; i+=1){
        if (len(l) > 10) break;
        l.append(i);
    }
    return l;
}
a = b = 4;
c = create_list(1+a*5);
if (a == 0) a += 1;
b += -1;
printf("%d %d %d\\n", a, b, len(c));
"""

_PYC_CTRL_2 = """\
fib(n){
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}
s = 0;
k = 1;
while (k <= 6){
    if (k == 4){
        k += 1;
        continue;
    }
    s += fib(k);
    k += 1;
}
printf("fibsum=%d\\n", s);
"""

_PYC_CTRL_3 = """\
// Chained assignment, list mutation, and modulo
items = [3, 6, 9, 12];
items[1] *= 2;
acc = 0;
for(i=0; i<len(items); i++){
    acc += items[i];
}
printf("%s:%d\\n", "total", acc % 100);
"""

_PYC_CTRL_4 = """\
gcd(x, y){
    while (y != 0){
        t = x % y;
        x = y;
        y = t;
    }
    return x;
}
printf("%d,%d%%\\n", gcd(84, 30), gcd(21, 14));
"""

_MINDSTONE_CTRL_1 = """\
start --> {
    ent var1 = 3!
    ptr(var1)!
    ptr(var1 * 10)!
    ptr(1)!
}
"""

_MINDSTONE_CTRL_2 = """\
start --> {
    ent i = 0!
    ent sum = 0!
    while (i <= 5) {
        sum = sum + i!
        i++!
    }!
    ptr(sum)!
}
"""

_MINDSTONE_CTRL_3 = """\
start --> {
    ent x = 7.0!
    pdec y = 2.5!
    ctr mark = 'M'!
    if (x < 5) {
        ptr("low")!
    } else if (x == 7 && y > 2.0) {
        ptr(mark)!
        ptr(x * y)!
    } else {
        ptr("other")!
    }!
}
"""

_MINDSTONE_CTRL_4 = """\
start --> {
    ent empty!
    empty = 9!
    if (false || !(empty != 9)) {
        ptr("matched")!
    } else {
        ptr("missed")!
    }!
}
"""

_GAZ_CTRL_1 = """\
fn add_tax(int $n): float {
    return $n * 1.5;
}

$xs = [1, 2, 3, 4];
$ys = $xs;
$ys = push($ys, 5);
$res = $xs
    |> filter($x -> $x % 2 == 0)
    |> map($x -> $x * 10);
echo len($xs) .. ":" .. len($ys) .. ":" .. join($res, ",") .. ":" .. add_tax(4);
"""

_GAZ_CTRL_2 = """\
$books = {"1" => "Dune", "2" => "Foundation"};
$missing = $books["9"] ?? "Unknown";
try {
    echo $books["9"];
} catch (Error $e) {
    echo $missing .. "|" .. upper($books["1"]);
}
"""

_GAZ_CTRL_3 = """\
$profile = "javascript:alert(1)";
$title = "<script>";
echo html"<a href=\\"{$profile}\\">{$title}</a>";

fn bracket($parts, $vals) {
    $out = $parts[0];
    $i = 0;
    while ($i < len($vals)) {
        $out = $out .. "[" .. $vals[$i] .. "]" .. $parts[$i + 1];
        $i = $i + 1;
    }
    return $out;
}
$a = 7;
$b = 9;
echo bracket"x={$a},y={$b}";
"""

_GAZ_CTRL_4 = """\
$sum = 0;
for ($n in [2, 4, 6, 8]) {
    $label = match ($n) {
        2 => "two",
        6 => "six",
        _ => "num",
    };
    if ($label == "num") {
        $sum = $sum + $n;
    }
}
echo $sum;
"""

_LYCHEE_CTRL_1 = """\
struct Item {
    name str
    qty int
}

fn parse_item(line str) !Item {
    parts := split(line, "=")
    if len(parts) != 2 {
        fail "bad line: ${line}"
    }
    return Item{name: trim(parts[0]), qty: parse_int(trim(parts[1]))?}
}

fn main() ! {
    for line in ["bolts = 9", "nuts", "washers = 4"] {
        item := parse_item(line) catch e {
            println("ignored: ${e}")
            continue
        }
        println("${item.name}:${item.qty}")
    }
}
"""

_LYCHEE_CTRL_2 = """\
fn safe_div(a int, b int) !int {
    if b == 0 {
        fail "zero divisor"
    }
    return a / b
}

fn main() ! {
    x := safe_div(42, 6)?
    y := safe_div(10, 0) or -1
    println("${x},${y}")
}
"""

_LYCHEE_CTRL_3 = """\
fn fib(n int) int {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

fn main() {
    i := 4
    acc := 0
    while i < 8 {
        acc = acc + fib(i)
        i = i + 1
    }
    println(acc)
}
"""

_LYCHEE_CTRL_4 = """\
test "parse" {
    assert parse_int("7")? == 7
}

fn main() ! {
    vals := ["10", "bad", "25"]
    sum := 0
    for v in vals {
        n := parse_int(v) or 0
        sum = sum + n
    }
    println("sum=${sum}")
}
"""


SPECS = {
    'wasmin84024': (
        'wasmin',
        'Wasmin functional/concatenative/linearly-typed WASM-level language (def/fun/let/mut/set/>/records/arrays/if-else/loop/ext def log) / CPython WASI',
        'https://github.com/renatoathaydes/wasmin',
        [
            (_WASMIN_CTRL_1, '5\n7\n'),
            (_WASMIN_CTRL_2, '15:120\n'),
            (_WASMIN_CTRL_3, 'Johan:36\n'),
            (_WASMIN_CTRL_4, '30,7,42\n'),
        ],
        [
            'ext def log [T];\nfun main = (let x = 1; set x = 2; log x);\n',
            'ext def log [T];\nfun consume s = s;\nfun main = (let s = "hi"; let a = consume s; log s);\n',
            'ext def log [T];\ndef f [i32] i32;\nfun f a b = add a b;\nfun main = log (f 1 2);\n',
        ],
    ),
    'pyc84024': (
        'pyc_compiler',
        'pyc_compiler custom C-like dynamically-typed scripting language (fname(args){...}/list()/len()/.append()/for/while/if-else/printf) / CPython WASI',
        'https://github.com/boywhp/pyc_compiler',
        [
            (_PYC_CTRL_1, '4 3 11\n'),
            (_PYC_CTRL_2, 'fibsum=17\n'),
            (_PYC_CTRL_3, 'total:36\n'),
            (_PYC_CTRL_4, '6,7%\n'),
        ],
        [
            'printf("%d", missing_var);\n',
            'f(a){ return a; }\nprintf("%d", f(1, 2));\n',
            'break;\n',
        ],
    ),
    'mindstone84024': (
        'mindstone-online-code-editor',
        'MindStone strongly-typed imperative language (start --> {...}/! EOL/ent/pdec/ctr/null/++/if-else if-else/while/ptr(...)!) / CPython WASI',
        'https://github.com/Coolhatena/mindstone-online-code-editor',
        [
            (_MINDSTONE_CTRL_1, '3\n30\n1\n'),
            (_MINDSTONE_CTRL_2, '15\n'),
            (_MINDSTONE_CTRL_3, 'M\n17.5\n'),
            (_MINDSTONE_CTRL_4, 'matched\n'),
        ],
        [
            'ent x = 3!\nptr(x)!\n',
            'start --> {\n    ent x = 3\n    ptr(x)!\n}\n',
            'start --> {\n    ent x = \'a\'!\n    ptr(x)!\n}\n',
        ],
    ),
    'gaz84024': (
        'gazlang',
        'GazLang strict self-hosting scripting language ($vars/value-copied lists & maps/??/|>/fn/lambdas/tagged strings/match/try-catch/echo) / CPython WASI',
        'https://github.com/panzer-planet/gazlang',
        [
            (_GAZ_CTRL_1, '4:5:20,40:6.0\n'),
            (_GAZ_CTRL_2, 'Unknown|DUNE\n'),
            (_GAZ_CTRL_3, '<a href="about:invalid#blocked">&lt;script&gt;</a>\nx=[7],y=[9]\n'),
            (_GAZ_CTRL_4, '12\n'),
        ],
        [
            'echo "5" + 5;\n',
            '$m = {"a" => 1};\necho $m["missing"];\n',
            'fn f(int $x) { return $x; }\necho f("nope");\n',
        ],
    ),
    'lychee84024': (
        'lychee',
        'Lychee statically-checked language with explicit ! error propagation (?, or, catch), structs, :=, for/while, ${expr}, and print/println / CPython WASI',
        'https://github.com/martindevbr/lychee',
        [
            (_LYCHEE_CTRL_1, 'bolts:9\nignored: bad line: nuts\nwashers:4\n'),
            (_LYCHEE_CTRL_2, '7,-1\n'),
            (_LYCHEE_CTRL_3, '29\n'),
            (_LYCHEE_CTRL_4, 'sum=35\n'),
        ],
        [
            'fn main() {\n    x := parse_int("7")\n    println(x)\n}\n',
            'fn f() int {\n    fail "boom"\n}\nfn main() {\n    println(f())\n}\n',
            'x := 1\nfn main() {\n    println(x)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84024a.py', k], tests, ref)
