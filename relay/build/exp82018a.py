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


def _escape_squote(s):
    out = []
    for c in s:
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


def emit_kir(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kIr. wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{')
    er = _escape_c_double(right).replace('{', '\\{')
    prog = 'print."' + el + D + er + '"\n'
    return _make_source(raw, prog, 'kir82018')


def emit_simple(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Language Simple wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'simple82018')


def emit_skarlett(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "stdout('" + _escape_squote(left) + D + _escape_squote(right) + "')\n"
    return _make_source(raw, prog, 'skarlett82018')


def emit_ssharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'Console.Write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ss82018')


def emit_nero(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'echo("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'nero82018')


wrap = {
    'kir82018': emit_kir,
    'simple82018': emit_simple,
    'skarlett82018': emit_skarlett,
    'ss82018': emit_ssharp,
    'nero82018': emit_nero,
}


# --- Positive controls & negative checks ---

_KIR_CTRL_1 = """\
def.is_prime(n) {
    if. n < 2 { return false }
    d = 2
    while. d * d <= n {
        if. n % d == 0 { return false }
        d += 1
    }
    return true
}

def.square(x) {
    return x * x
}

def.is_odd(n) {
    return n % 2 == 1
}

primes = 1..15 |? is_prime
print.primes
print.sum(1..6 |? is_odd |>> square)
"""

_KIR_CTRL_2 = """\
fix LIMIT = 100

def.withdraw(balance, amount)
    need. amount > 0
    need. amount <= balance
{
    return balance - amount
}

score = 93
match. score {
    100 -> print."perfect"
    90..99 -> print."great"
    _ -> print."other"
}
print."left={withdraw(LIMIT, 35)} mod={-7 % 3} xor={true oft false}"
"""

_KIR_CTRL_3 = """\
nums = [10, 20, 30]
nums[1] = 25
a = int("42") ?? 0
b = int("nope") ?? 7
c = nums[99] ?? 5
print."{a + b + c} {join(split(\"a,b,c\", \",\"), \"-\")}"
"""

_SIMPLE_CTRL_1 = """\
abstract class GameMain {
    str name
    str tag
    bool active
    fn awake() {
    }
    fn update() {
    }
}

class Jogador : GameMain {
    float velocidade

    fn init(str nome, float vel) {
        self.name = nome
        self.tag = "jogador"
        self.active = true
        self.velocidade = vel
    }

    override fn awake() {
        print("awake", self.name)
    }

    override fn update() {
        print(self.name, "vel:", self.velocidade)
    }
}

Jogador p = Jogador("Heroi", 7.5)
gamemain_run(p, 2)
"""

_SIMPLE_CTRL_2 = """\
fn fib(int n) {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

int total = 0
for int i = 0; i < 6; i++ {
    if i == 2 {
        continue
    }
    total += fib(i)
}
print(total)
"""

_SIMPLE_CTRL_3 = """\
int x = 10
int y = 3
while y > 0 {
    x += 2
    y--
}
bool ok = (x == 16) && !(y != 0)
print(ok, x / 5, x % 5)
"""

_SKARLETT_CTRL_1 = """\
#! Skarlett arithmetic, hex/bin, and logic gates
a = 64 + (- 32)
b = bx10101 xor bx01110
c = hx1A
stdout(string(a) + ':' + string(b) + ':' + string(int(c)) + '\\n')
"""

_SKARLETT_CTRL_2 = """\
# Multi-line comment
  testing loops and functions #
fnc applyTwice(f, x) {
    return f(f(x))
}
fnc addThree(n) {
    return n + 3
}
acc = 0
from i = 10 to 4 step -2 {
    if i == 6 {
        continue
    }
    acc += i
}
stdout(string(acc) + ':' + string(applyTwice(addThree, 5)) + '\\n')
"""

_SKARLETT_CTRL_3 = """\
tbl = hash
set(tbl, 'lang', 'Skarlett')
items = []
items += 'alpha'
items += 'beta'
setIndex(items, 1, fragment(get(tbl, 'lang'), 1, 4))
stdout(join(items, '|') + ':' + type(hxF1) + ':' + string(binSplit(bx101)) + '\\n')
"""

_SSHARP_CTRL_1 = """\
int Fact(int n) {
    if (n <= 1) return 1;
    return n * Fact(n - 1);
}

int[] nums = { 5, 1, 4, 2, 3 };
Array.Sort(nums);
int idx = Array.IndexOf(nums, 4);
Console.WriteLine("fact={0} idx={1} len={2}", Fact(5), idx, nums.Length);
"""

_SSHARP_CTRL_2 = """\
string raw = "  hello ssharp  ";
string clean = raw.Trim().Replace("ssharp", "S#").ToUpper();
ulong big = Convert.ToUInt64("42");
char ch = Convert.ToChar(65);
Console.Write(clean, " ", big, " ", ch);
Console.WriteLine("!");
"""

_SSHARP_CTRL_3 = """\
int[] arr = new int[4];
Array.Fill(arr, 7);
arr[2] = 10;
int sum = 0;
for (int i = 0; i < arr.Length; i++) {
    sum += arr[i];
}
string n = null;
string s = n + "ok";
Console.WriteLine(s + ":" + Convert.ToString(sum));
"""

_NERO_CTRL_1 = """\
def make_item(name, amount) {
    return { name = name, amount = amount }
}

def find(list, fn) {
    for item = list {
        if fn(item) { return item }
    }
    return nil
}

grocery = [
    make_item('apples', 12),
    make_item('pears', 5),
]
hit = find(grocery, def(itm) { itm.name == 'apples' })
if hit != nil {
    echo('buy ', hit.amount, ' ', hit.name, '\\n')
}
"""

_NERO_CTRL_2 = """\
nums = [1, 2, 3, 4, 5]
for val, idx = nums {
    if idx == 2 { next }
    nums[idx] = val * 2
}
echo(typeof(nums), ':', len(nums), ':', nums[0], ',', nums[2], ',', nums[4], '\\n')
"""

_NERO_CTRL_3 = """\
orig = [10, 20]
copy_v = dup(orig)
push(copy_v, 30)
i = 0
sum = 0
while i < 10 {
    i = i + 1
    if i == 3 { next }
    if i == 6 { break }
    sum = sum + i
}
echo(len(orig), ':', len(copy_v), ':', sum, '\\n')
"""


SPECS = {
    'kir82018': (
        'kir-lang',
        'kIr. statically type-checked language (print./fix/def./need./if./while./each./match./pipes/??) / CPython WASI',
        'https://github.com/gandalf471/kir-lang',
        [
            (_KIR_CTRL_1, '[2, 3, 5, 7, 11, 13]\n35\n'),
            (_KIR_CTRL_2, 'great\nleft=65 mod=2 xor=true\n'),
            (_KIR_CTRL_3, '54 a-b-c\n'),
        ],
        [
            'count = 0\ncount = 1.5\nprint.count\n',
            'n = int("42")\nprint.n\n',
            'secret = 10\ndef.leak() { return secret }\nprint.leak()\n',
        ],
    ),
    'simple82018': (
        'lang-simple-AI',
        'Language Simple (.si) statically typed OOP language (class/abstract/override/init/self/if/while/for/print) / CPython WASI',
        'https://github.com/Emersonfeernandes/lang-simple-AI',
        [
            (_SIMPLE_CTRL_1, 'awake Heroi\nHeroi vel: 7.5\nHeroi vel: 7.5\n'),
            (_SIMPLE_CTRL_2, '11\n'),
            (_SIMPLE_CTRL_3, 'true 3 1\n'),
        ],
        [
            'abstract class Base {\n    fn ping() { }\n}\nBase b = Base()\n',
            'int x = "not_an_int"\n',
        ],
    ),
    'skarlett82018': (
        'SkarlettDocumentation',
        'Skarlett language (hx/bx literals, single-quoted strings, hash, logic gates, while/from/do..until/for, fnc, stdout) / CPython WASI',
        'https://github.com/skarlett-language/SkarlettDocumentation',
        [
            (_SKARLETT_CTRL_1, '32:bx11011:26\n'),
            (_SKARLETT_CTRL_2, '22:11\n'),
            (_SKARLETT_CTRL_3, 'alpha|karl:hexanumber:[1, 0, 1]\n'),
        ],
        [
            'a = 64 + -32\nstdout(a)\n',
            'stdout("double quotes invalid")\n',
        ],
    ),
    'ss82018': (
        'SSharp',
        'S# C#-inspired statically typed language (int/bool/string/ulong/char/arrays/Console.WriteLine/String.Format/Convert/Array) / CPython WASI',
        'https://github.com/sametbilir33/SSharp',
        [
            (_SSHARP_CTRL_1, 'fact=120 idx=3 len=5\n'),
            (_SSHARP_CTRL_2, 'HELLO S# 42 A!\n'),
            (_SSHARP_CTRL_3, 'ok:31\n'),
        ],
        [
            'double f = 1.5;\nConsole.WriteLine(f);\n',
            'int[] a = { 1, 2 };\nConsole.WriteLine(a[5]);\n',
        ],
    ),
    'nero82018': (
        'nerolang',
        'Nero dynamic scripting language (def/if/elif/else/while/for/next/break/dict/list/closure/echo/builtins) / CPython WASI',
        'https://github.com/pra1rie/nerolang',
        [
            (_NERO_CTRL_1, 'buy 12 apples\n'),
            (_NERO_CTRL_2, 'list:5:2,3,10\n'),
            (_NERO_CTRL_3, '2:3:12\n'),
        ],
        [
            'echo(undefined_var)\n',
            'def f(x) {\n    return x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82018a.py', k], tests, ref)
