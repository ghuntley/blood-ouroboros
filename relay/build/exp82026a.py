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


def emit_lizard(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LIZARD wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'say "' + el + D + er + '"\n'
    return _make_source(raw, prog, 'lizard82026')


def emit_yen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Yen wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'yen82026')


def emit_liil(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'del cpu.\n'
        '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" >> op@cpu.\n'
    )
    return _make_source(raw, prog, 'liil82026')


def emit_mafi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '","";\n'
    return _make_source(raw, prog, 'mafi82026')


def emit_tkom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('TKOM wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'tkom82026')


def emit_caligo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Caligo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'caligo82026')


def emit_kinema(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kinema wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'kinema82026')


wrap = {
    'lizard82026': emit_lizard,
    'yen82026': emit_yen,
    'liil82026': emit_liil,
    'mafi82026': emit_mafi,
    'tkom82026': emit_tkom,
    'caligo82026': emit_caligo,
    'kinema82026': emit_kinema,
}


# --- Positive controls ---

_LIZARD_CTRL_1 = """\
import lz.math as math
import lz.string as string
import ./toolbox as toolbox

say math.sqrt(16)
say string.upper("lizard")
say toolbox.factorial(5)
"""

_LIZARD_CTRL_2 = """\
x = 10
y = 20
if x < y
    say x + y
else
    say 0

total = 0
i = 1
while i <= 4
    total += i
    i += 1
say "sum=${total}"
"""

_LIZARD_CTRL_3 = """\
fn add(a, b)
    return a * 2 + b

nums = [1, 2, 3]
push(nums, 4)
say join(nums, "-")
each item in [10, 20]
    say add(item, 5)
animate("Checking", 3, 0)
print("Ready!")
"""

_YEN_CTRL_1 = """\
// Yen feature check
bool isEven(int n) {
    if (n == 0) {
        return true;
    } else {
        return isEven(n - 1) == false;
    }
}

double average(double a, double b) {
    return (a + b) / 2;
}

int count = 0;
while (count < 5) {
    print count;
    count = count + 1;
}

for (int i = 0; i < 3; i = i + 1) {
    if (isEven(i) and i > 0) {
        print "even and positive";
    } else if (isEven(i) or i == 0) {
        print "even or zero";
    } else {
        print "odd";
    }
}

string label = "result";
double avg = average(2.5, 7.5);
bool valid = (avg > 0 and avg != 100);
if (!valid) {
    print "invalid";
}
print label;
"""

_YEN_CTRL_2 = """\
int fact(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

print fact(6);
print average_check(3, 4);

int average_check(int a, int b) {
    return (a + b) * 10;
}
"""

_YEN_CTRL_3 = """\
void show(string msg, int times) {
    for (int k = 0; k < times; k = k + 1) {
        if (k % 2 == 0) {
            print msg;
        }
    }
}

show("yen-ok", 4);
"""

_LIIL_CTRL_1 = """\
del cpu.

mian << a {
  "Hello world: " >> op@cpu.
  make sum 0.
  make first O.
  loli a > 0 {
    !first nara " + " >> op@cpu.
    make first X.
    a >> op@cpu.
    make sum sum + a.
    make a < a.
  }
  (" = " + sum + "\\n") >> op@cpu.
}

10 >> mian.
"""

_LIIL_CTRL_2 = """\
del cpu.

make me lol.
make name@me "Shimakaze".
make age@me 17.
"Hello, " + name@me >> op@cpu.
" Age: " + age@me >> wcop@cpu.

make copy me.
(copy = me) >> op@cpu.
" " >> op@cpu.
make other lol.
(!me) = other >> wcop@cpu.
"""

_LIIL_CTRL_3 = """\
rm ut.
rm ll.
rm tp.
rm cpu.

make lst lol.
lst | 10 >> hasu@ll.
lst | 20 >> hasu@ll.
lst | 30 >> hasu@ll.
lst | 1 >> niji@ll.
loli val qaq lst {
    val + " " >> op@cpu.
}
"\\n" >> op@cpu.
make parts "a,b" | "," >> ss@tp.
(len@parts = 2) | "split len" >> assert@ut.
make n "42" >> i@tp.
(n + 8) >> wcop@cpu.
"""

_MAFI_CTRL_1 = """\
n=26;
if(n<1)
  n=1;
else
  n=round(n);
a=10000;
b=0;
c=14*n;
d=0;
e=0;
f=M[](c,1,a/5);
g=0;

_v_width=-4;
_v_prec=3;

d=0;
g=2*c;
for(b=c;;d*=b){
  d+=f[b,1]*a;
  f[b,1]=d%--g;
  d=fix(d/g--);
  --b;
  if(!b)
    break;
}
c-=14;
(e+fix(d/a))*1e-3,"";
e=d%a;

_v_prec=0;
for(;;){
  d=0;
  g=2*c;
  if(!g)
    break;
  for(b=c;;d*=b){
    d+=f[b,1]*a;
    f[b,1]=d%--g;
    d=fix(d/g--);
    --b;
    if(!b)
      break;
  }
  c-=14;
  e+fix(d/a),"";
  e=d%a;
}
"""

_MAFI_CTRL_2 = """\
m=M[](2,3,0);
for(r=1;r<=2;++r){
  for(c=1;c<=3;++c){
    m[r,c]=r*10+c;
  }
}
s=0;
for(r=1;r<=2;r++){
  for(c=1;c<=3;c++){
    s+=m[r,c];
  }
}
s;
"""

_MAFI_CTRL_3 = """\
x=0;
for(i=1;i<=10;i++){
  if(i%2==0)
    continue;
  if(i>7)
    break;
  x+=i;
}
"sum=",x,"\n";
"""

_TKOM_CTRL_1 = """\
func sum(a: int, b: int, c: int) -> int
{
    return a + b + c;
}

func increment(a: int)
{
    a += 1;
}

func main()
{
    var x := sum(-8, 11, 0);
    increment(x);
    print(string(x));
}
"""

_TKOM_CTRL_2 = """\
func my_sort(a: Pair[string, int], b: Pair[string, int]) -> bool
{
    return a.value < b.value;
}

func main()
{
    var prices: Dict[string, int];
    prices["apple"] = 420;
    prices["banana"] = 480;
    prices["orange"] = 445;
    prices["mango"] = 500;
    prices["lime"] = 430;

    var query: []Pair[string, float];
    query = for item, price in prices
            where price >= 400 && price <= 450
            orderby item
            select item, float(price) / 100.0;

    for item, price in query {
        print(item ++ " : " ++ string(price));
    }
}
"""

_TKOM_CTRL_3 = """\
func main()
{
    var numbers: []int;
    numbers.push(1);
    numbers.push(2);
    numbers.push(3);
    numbers.push(4);
    var i := 0;
    while i < numbers.size() {
        numbers[i] *= numbers[i];
        i += 1;
    }
    while numbers.size() > 0 {
        print(string(numbers[numbers.size() - 1]));
        numbers.pop();
    }
}
"""

_CALIGO_CTRL_1 = """\
fn fib(n) {
  if n < 2 { n } else { fib(n - 1) + fib(n - 2) }
}

let evenSquares = range(7)
  |> map(fn(n) { n * n })
  |> filter(fn(n) { n % 2 == 0 })

print("fib(10) = ${fib(10)}")
print("even squares: ${evenSquares}")

match evenSquares {
  [] => print("nothing"),
  [first, ...rest] => print("first ${first}, then ${len(rest)} more")
}
"""

_CALIGO_CTRL_2 = """\
let scores = { alice: 10, bob: 7, carol: 12 }
let total = scores
  |> values()
  |> filter(fn(s) { s > 7 })
  |> sum()
print("total=${total}")

let xs = [1, 2, 3]
let ys = setAt(xs, 1, 99)
print(xs, ys)
"""

_CALIGO_CTRL_3 = """\
fn makeAdder(k) {
  fn(x) { x + k }
}
const add5 = makeAdder(5)
for i, v in ["x", "y"] {
  print("${i}:${v}:${add5(i)}")
}
"""

_KINEMA_CTRL_1 = """\
let height = 40
let parts = 0

while parts < 4 {
    move_to(150, height)
    grip open
    height = height + 30
    parts = parts + 1
}

if parts == 4 and height > 150 {
    say "Stack complete"
} else {
    say "Something went wrong"
}
home
"""

_KINEMA_CTRL_2 = """\
speed 50
home
let count = 0
repeat 3 {
    move_to(120, 80)
    grip close
    move_to(-100, 60)
    grip open
    count = count + 1
}
if reach(200, 150) {
    say "reachable"
} else {
    say "out of reach"
}
say count
"""

_KINEMA_CTRL_3 = """\
let d = sqrt(30 * 30 + 40 * 40)
say abs(-15)
say d
if reach(30, 40) and not reach(300, 50) {
    say "ok"
}
"""


SPECS = {
    'lizard82026': (
        'LIZARD',
        'LIZARD native Rust indentation-based language (say/if/while/repeat/each/modules/toolbox) / CPython WASI',
        'https://github.com/surjolive/LIZARD',
        [
            (_LIZARD_CTRL_1, '4\nLIZARD\n120\n'),
            (_LIZARD_CTRL_2, '30\nsum=10\n'),
            (_LIZARD_CTRL_3, '1-2-3-4\n25\n45\nReady!\n'),
        ],
        [
            'say "unclosed\n',
            'say unknown_var\n',
        ],
    ),
    'yen82026': (
        'Yen-Compiler',
        'Yen statically-typed scripting language (int/double/bool/string/void/recursion/for/while/print) / CPython WASI',
        'https://github.com/ithropic/Yen-Compiler',
        [
            (_YEN_CTRL_1, '0\n1\n2\n3\n4\neven or zero\nodd\neven and positive\nresult\n'),
            (_YEN_CTRL_2, '720\n70\n'),
            (_YEN_CTRL_3, 'yen-ok\nyen-ok\n'),
        ],
        [
            'int x = "bad";\nprint x;\n',
            'int x = 1\nprint x;\n',
        ],
    ),
    'liil82026': (
        'lIIl',
        'lIIl intuitive period-terminated node language (del/rm/make/lol/Tuple/nara/loli ovo-qaq/op@cpu) / CPython WASI',
        'https://github.com/KCFindstr/lIIl',
        [
            (_LIIL_CTRL_1, 'Hello world: 10 + 9 + 8 + 7 + 6 + 5 + 4 + 3 + 2 + 1 = 55\n'),
            (_LIIL_CTRL_2, 'Hello, Shimakaze Age: 17\ntrue true\n'),
            (_LIIL_CTRL_3, '10 30 \n50\n'),
        ],
        [
            '"no cpu" >> op@cpu.\n',
            'rm ut.\nX | "forced fail" >> assert@ut.\n',
        ],
    ),
    'mafi82026': (
        'mafi',
        'Mafi Math Friendly Interpreter (C-style for/if/break/M[] 2D matrices/round/fix/_v_width/_v_prec) / CPython WASI',
        'https://github.com/HuidaeCho/mafi',
        [
            (_MAFI_CTRL_1, '3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679821'),
            (_MAFI_CTRL_2, '102\n'),
            (_MAFI_CTRL_3, 'sum=16\n'),
        ],
        [
            'm=M[](2,2,0); m[5,1];\n',
            'break;\n',
        ],
    ),
    'tkom82026': (
        'tkom-interpreter',
        'TKOM statically-typed scripting language (func/var/Pair/Dict/arrays/pass-by-ref/++/queries/print) / CPython WASI',
        'https://github.com/joszker/tkom-interpreter',
        [
            (_TKOM_CTRL_1, '4\n'),
            (_TKOM_CTRL_2, 'apple : 4.2\nlime : 4.3\norange : 4.45\n'),
            (_TKOM_CTRL_3, '16\n9\n4\n1\n'),
        ],
        [
            'func main() {\n    var x := 1 == true;\n}\n',
            'func helper() {\n    print("no main");\n}\n',
        ],
    ),
    'caligo82026': (
        'caligo',
        'Caligo expression-oriented language (let/const/fn closures/immutable data/pipes |>/match/for/print) / CPython WASI',
        'https://github.com/jhhjdjj/caligo',
        [
            (_CALIGO_CTRL_1, 'fib(10) = 55\neven squares: [0, 4, 16, 36]\nfirst 0, then 3 more\n'),
            (_CALIGO_CTRL_2, 'total=22\n[1, 2, 3] [1, 99, 3]\n'),
            (_CALIGO_CTRL_3, '0:x:5\n1:y:6\n'),
        ],
        [
            'const x = 1\nx = 2\n',
            'match [1, 2] {\n  [] => print("empty")\n}\n',
        ],
    ),
    'kinema82026': (
        'kinema',
        'Kinema 2-link robot-arm scripting language (let/repeat/while/if/home/grip/move_to/reach/sqrt/say) / CPython WASI',
        'https://github.com/sarjilsajid/kinema',
        [
            (_KINEMA_CTRL_1, 'Stack complete\n'),
            (_KINEMA_CTRL_2, 'out of reach\n3\n'),
            (_KINEMA_CTRL_3, '15\n50\nok\n'),
        ],
        [
            'move_to(300, 50)\n',
            'let x = @\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82026a.py', k], tests, ref)
