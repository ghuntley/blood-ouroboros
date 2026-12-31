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


def _escape_c_double(s, escape_hash=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif escape_hash and c == '#':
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


def emit_harpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'function main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'harpy84044')


def emit_quarz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left, escape_hash=True) + D + _escape_c_double(right, escape_hash=True) + '")\n'
    return _make_source(raw, prog, 'quarz84044')


def emit_tater(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tater wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'tater84044')


def emit_tg(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '", end="");\n'
    return _make_source(raw, prog, 'tg84044')


def emit_blan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Blan wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'Haan Meri Jaan\n'
        'bolna "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'Bhag Bsdk\n'
    )
    return _make_source(raw, prog, 'blan84044')


def emit_foxcat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'foxcat84044')


def emit_pyrthon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pyrthon wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'vazi main() [\n'
        '    aspresenti("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        ']\n'
    )
    return _make_source(raw, prog, 'pyrthon84044')


wrap = {
    'harpy84044': emit_harpy,
    'quarz84044': emit_quarz,
    'tater84044': emit_tater,
    'tg84044': emit_tg,
    'blan84044': emit_blan,
    'foxcat84044': emit_foxcat,
    'pyrthon84044': emit_pyrthon,
}


# --- Positive controls & negative checks ---

_HARPY_CTRL_1 = """\
include { IO, ARRAYS };

var label: string = "gcd=";

function compute_gcd(a: int, b: int): int {
    var i = 1;
    var gcd: int = 1;
    while i <= a and i <= b {
        if a % i == 0 and b % i == 0 {
            gcd = i;
        }
        i++;
    }
    return gcd;
}

function main() {
    var s1: string = "48";
    var s2: string = "18";
    if is_valid_number(s1) and is_valid_number(s2) {
        print(label + to_string(compute_gcd(to_int(s1), to_int(s2))) + "\\n");
    }
}
"""

_HARPY_CTRL_2 = """\
function fib(n: int): int {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

function main() {
    var k = 7;
    if var_exists(&k) and not (k < 0) {
        print("fib=" + to_string(fib(k)) + "\\n");
    }
}
"""

_HARPY_CTRL_3 = """\
var items: string[] = ["alpha", "beta", "gamma"];

function main() {
    array_print(items);
}
"""

_HARPY_CTRL_4 = """\
function classify(x: int): string {
    if x < 0 or x == 0 {
        return "nonpos";
    } else {
        return "pos";
    }
}

function main() {
    print(classify(-2) + ":" + classify(0) + ":" + classify(9) + "\\n");
}
"""

_QUARZ_CTRL_1 = """\
data WordCount(word: String, count: Int)
  include Comparable[WordCount]
  def <=>(other: WordCount) -> Int = other.count <=> count
end

def count_words(text: String) -> Hash[String, Int]
  text.downcase.scan(/[a-z']+/).tally
end

counts = ["alpha beta alpha", "beta gamma alpha"].map { |t| count_words(t) }
total = counts.reduce({}) { |acc, h| acc.merge(h) { |_, a, b| a + b } }
items = total.map { |word, count| WordCount.new(word, count) }.sort.first(2)
items.each { |wc| puts "#{wc.word}: #{wc.count}" }
"""

_QUARZ_CTRL_2 = """\
def fact(n: Int) -> Int
  if n <= 1
    return 1
  else
    return n * fact(n - 1)
  end
end

nums = [1, 2, 3, 4, 5].select { |x| x > 2 }.map { |x| fact(x) }
puts nums.join(",")
"""

_QUARZ_CTRL_3 = """\
def describe(code: Int) -> String
  case code
  in 1 then "one"
  in 2 then "two"
  else "other"
  end
end

i = 1
out = []
while i <= 3
  out = out.push(describe(i))
  i = i + 1
end
puts out.join("|")
"""

_QUARZ_CTRL_4 = """\
data Pair(a: Int, b: Int)
  def sum() -> Int = a + b
end

p = Pair.new(19, 23)
print "sum=#{p.sum}\\n"
"""

_TATER_CTRL_1 = """\
#!/usr/bin/tater
type WorkSites {
    let RESIDENTIAL = 0x1;
    let COMMERCIAL = 0x2;
}

type WorkCounter {
    let name;
    let counter = 0;
    fn init(name) {
        self.name = name;
    }
    fn work(locations) {
        for (let i = 0; i < locations.len(); i++) {
            self.counter++;
            let w = locations[i];
            switch (w["site"]) {
                case WorkSites.RESIDENTIAL: {
                    print(self.name + ":" + str(self.counter) + ":res");
                }
                case WorkSites.COMMERCIAL: {
                    print(self.name + ":" + str(self.counter) + ":com");
                }
            }
        }
    }
}

let wc = WorkCounter("p1");
let order = [
    {"site": WorkSites.RESIDENTIAL},
    {"site": WorkSites.COMMERCIAL}
];
wc.work(order);
"""

_TATER_CTRL_2 = """\
fn gcd(a, b) {
    while (b != 0) {
        let t = a % b;
        a = b;
        b = t;
    }
    return a;
}

print(gcd(1_360, 400));
"""

_TATER_CTRL_3 = """\
let xs = [10, 20, 30];
xs.push(40);
let s = 0;
for (let i = 0; i < xs.len(); i++) {
    s += xs[i];
}
print("total=" + str(s));
"""

_TATER_CTRL_4 = """\
fn make_adder(base) {
    fn add(x) {
        return base + x;
    }
    return add;
}

let add7 = make_adder(7);
print(add7(35));
"""

_TG_CTRL_1 = """\
class Scoreboard {
    var name;
    var points = 0;
    Scoreboard(name) {
        this.name = name;
    }
    function add(points) {
        this.points = this.points + points;
        return this.name + ": " + str(this.points);
    }
}

class DoubleScore extends Scoreboard {
    function add(points) {
        return super.add(points * 2);
    }
}

const score = DoubleScore("Tigers").add;
const rounds = [{"won": true, "points": 3}, {"won": true, "points": 4}];
for round in rounds {
    if round["won"] {
        print(score(round["points"]));
    }
}
"""

_TG_CTRL_2 = """\
const nums = [1, 2, 3, 4, 5, 6];
const evens = [x * 10 for x in nums if x % 2 == 0];
const squares = {k: k ** 2 for k in range(1, 4)};
print(f"evens={evens} sq3={squares[3]}");
"""

_TG_CTRL_3 = """\
function classify(n) {
    match n {
        case 0:
            return "zero";
        case 1:
            return "one";
        case _:
            return "many" if n > 1 else "neg";
    }
}

var out = [];
for (var i = -1; i <= 2; ++i) {
    out.append(classify(i));
}
print(out, end="\\n");
"""

_TG_CTRL_4 = """\
try {
    assert 2 + 2 == 5, "bad math";
} catch err {
    print(f"{err['kind']}:{err['message']}");
}
"""

_BLAN_CTRL_1 = """\
// Countdown and conditional check in Blan
Haan Meri Jaan
bhadwa n matlb 5
bhadwa sum matlb 0
JabTak n > 0 TabTak
    sum matlb sum + n
    n matlb n - 1
hogya
agar sum == 15 && sach tab
    bolna "sum=15"
nahi_toh
    bolna "wrong"
khtm
Bhag Bsdk
"""

_BLAN_CTRL_2 = """\
Haan Meri Jaan
bhadwa x matlb 12
agar x < 5 tab
    bolna "low"
warna x <= 15 tab
    bolna "mid"
nahi_toh
    bolna "high"
khtm
Bhag Bsdk
"""

_BLAN_CTRL_3 = """\
Haan Meri Jaan
bhadwa a matlb "Hello, "
bhadwa b matlb "Blan!"
bolna a + b
bhadwa ok matlb !(jhooth || jhooth) && (10 % 3 == 1)
bolna ok
Bhag Bsdk
"""

_BLAN_CTRL_4 = """\
Haan Meri Jaan
bhadwa i matlb 1
bhadwa prod matlb 1
JabTak i <= 4 TabTak
    prod matlb prod * i
    i matlb i + 1
hogya
bolna prod
Bhag Bsdk
"""

_FOXCAT_CTRL_1 = """\
def greet =
    -> name
    ["Hello, ", name, "!\\n"] concat
    print

"Foxcat" greet
"""

_FOXCAT_CTRL_2 = """\
def fact =
    dup 1 <=
    { pop 1 }
    { dup 1 - fact * }
    if

5 fact to_str println
"""

_FOXCAT_CTRL_3 = """\
def sum_sq =
    -> b
    -> a
    a a * b b * +

3 4 sum_sq to_str println
"""

_FOXCAT_CTRL_4 = """\
[10 20 + to_str, ":", 7 6 * to_str, "\\n"] concat print
"""

_PYRTHON_CTRL_1 = """\
nurmero fat(nurmero n) [
    si (n mernor 2) [
        vorte(1);
    ] sirnao [
        vorte(n verzes fat(n mernos 1));
    ]
]

vazi main() [
    nurmero res;
    res receba fat(5);
    aspresenti(res);
]
"""

_PYRTHON_CTRL_2 = """\
vazi main() [
    nurmero i, soma;
    i receba 1;
    soma receba 0;
    enquarto (i mernor 6) [
        soma receba soma maris i;
        i receba i maris 1;
    ]
    aspresenti(soma);
]
"""

_PYRTHON_CTRL_3 = """\
tersto saudar(tersto nome) [
    vorte("Oi " maris nome);
]

vazi main() [
    tersto msg;
    msg receba saudar("Pyrthon");
    aspresenti(msg);
]
"""

_PYRTHON_CTRL_4 = """\
vazi main() [
    nurmero a, b;
    a receba 3 maris 4 verzes 2;
    b receba a divirdido 2;
    si ((a marior 10) tambem contra (b iguar 0)) [
        aspresenti("ok");
    ] sirnao [
        aspresenti("no");
    ]
]
"""


SPECS = {
    'harpy84044': (
        'Harpy',
        'Harpy imperative Batch-targeted language (include/function/typed var/if-and-or-not/while/++/to_int/to_string/print/error) / CPython WASI',
        'https://github.com/markpwns1/Harpy',
        [
            (_HARPY_CTRL_1, 'gcd=6\n'),
            (_HARPY_CTRL_2, 'fib=13\n'),
            (_HARPY_CTRL_3, 'alpha\nbeta\ngamma\n'),
            (_HARPY_CTRL_4, 'nonpos:nonpos:pos\n'),
        ],
        [
            'var x = 1;\nfunction main() { print(to_string(x)); }\n',
            'function main() { var x: int = "bad"; print(x); }\n',
            'function helper() { print("hi"); }\n',
        ],
    ),
    'quarz84044': (
        'quarz',
        'Quarz statically-typed immutable Ruby-tradition language (data/def->Type/end/case-in/blocks/scan-tally-map-reduce-sort/#{}/puts/print) / CPython WASI',
        'https://github.com/quarz-lang/quarz',
        [
            (_QUARZ_CTRL_1, 'alpha: 3\nbeta: 2\n'),
            (_QUARZ_CTRL_2, '6,24,120\n'),
            (_QUARZ_CTRL_3, 'one|two|other\n'),
            (_QUARZ_CTRL_4, 'sum=42\n'),
        ],
        [
            'arr = [1, 2, 3]\narr[0] = 9\nputs arr\n',
            'def f(x: Int) -> Int = x + 1\nputs f("bad")\n',
            'puts missing_name\n',
        ],
    ),
    'tater84044': (
        'tater',
        'tater dynamically-typed scripting language (type/fn/self/let/for/while/switch-case/++/lists/maps/.len/str/print) / CPython WASI',
        'https://github.com/jaos/tater',
        [
            (_TATER_CTRL_1, 'p1:1:res\np1:2:com\n'),
            (_TATER_CTRL_2, '80\n'),
            (_TATER_CTRL_3, 'total=100\n'),
            (_TATER_CTRL_4, '42\n'),
        ],
        [
            'let x = 1;\nlet x = 2;\nprint(x);\n',
            'y = 10;\nprint(y);\n',
            'print(1 / 0);\n',
        ],
    ),
    'tg84044': (
        'Tiger-Programming-Language',
        'Tiger (.tg) dynamically-typed language (class/extends/super/this/const/var/function/for-in/match/comprehensions/try-catch/f-strings/print) / CPython WASI',
        'https://github.com/pattygcoding/Tiger-Programming-Language',
        [
            (_TG_CTRL_1, 'Tigers: 6\nTigers: 14\n'),
            (_TG_CTRL_2, 'evens=[20, 40, 60] sq3=9\n'),
            (_TG_CTRL_3, '[neg, zero, one, many]\n'),
            (_TG_CTRL_4, 'assertion failed:bad math\n'),
        ],
        [
            'const x = 5;\nx = 6;\nprint(x);\n',
            'class A { private var s = 1; }\nconst a = A();\nprint(a.s);\n',
            'x = 1;\nprint(x);\n',
        ],
    ),
    'blan84044': (
        'Compiler-Blan',
        'Blan Hindi-keyword esolang (Haan Meri Jaan...Bhag Bsdk/bhadwa/matlb/agar-tab-warna-nahi_toh-khtm/JabTak-TabTak-hogya/sach-jhooth/bolna) / CPython WASI',
        'https://github.com/Adityarya11/Compiler-Blan',
        [
            (_BLAN_CTRL_1, 'sum=15\n'),
            (_BLAN_CTRL_2, 'mid\n'),
            (_BLAN_CTRL_3, 'Hello, Blan!\nsach\n'),
            (_BLAN_CTRL_4, '24\n'),
        ],
        [
            'Haan Meri Jaan\nbolna 1\nBhag Bsdk\nbolna 2\n',
            'Haan Meri Jaan\nbhadwa x matlb "abc" - 1\nbolna x\nBhag Bsdk\n',
            'bhadwa x matlb 1\nbolna x\n',
        ],
    ),
    'foxcat84044': (
        'foxcat',
        'Fox statically-typed stack-based concatenative language (def ... =/-> bindings/lists/concat/quotations/if/print) / CPython WASI',
        'https://github.com/terahlunah/foxcat',
        [
            (_FOXCAT_CTRL_1, 'Hello, Foxcat!\n'),
            (_FOXCAT_CTRL_2, '120\n'),
            (_FOXCAT_CTRL_3, '25\n'),
            (_FOXCAT_CTRL_4, '30:42\n'),
        ],
        [
            '123 print\n',
            '"only" +\n',
            'unknown_word\n',
        ],
    ),
    'pyrthon84044': (
        'pyrthon',
        'Pyrthon rural-speech compiled language (nurmero/tersto/vazi/[...] blocks/receba/si-sirnao/enquarto/vorte/aspresenti/maris-mernos-verzes-divirdido) / CPython WASI',
        'https://github.com/AntonioFuziy/pyrthon',
        [
            (_PYRTHON_CTRL_1, '120\n'),
            (_PYRTHON_CTRL_2, '15\n'),
            (_PYRTHON_CTRL_3, 'Oi Pyrthon\n'),
            (_PYRTHON_CTRL_4, 'ok\n'),
        ],
        [
            'vazi main() [\n    nurmero x;\n    x receba "bad";\n    aspresenti(x);\n]\n',
            'vazi main() [\n    x receba 1;\n    aspresenti(x);\n]\n',
            'vazi helper() [\n    aspresenti(1);\n]\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84044a.py', k], tests, ref)
