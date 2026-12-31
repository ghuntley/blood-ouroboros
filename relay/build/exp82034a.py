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


def emit_hue(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('HUE puts wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '(do int\n'
        '    (puts "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    (return 0)\n'
        ')\n'
    )
    return _make_source(raw, prog, 'hue82034')


def emit_lop(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'lop82034')


def emit_ascension(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ascension print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ascension82034')


def emit_runtime(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RUNTIME print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'runtime82034')


def emit_cvolt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CVolt Out wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fun:i32 Main()\n'
        '{\n'
        '    Out("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cvolt82034')


def emit_adib(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Adib Lang print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'adib82034')


def emit_unit68(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '/main\n'
        '    syscall 1 "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        '\\\n'
    )
    return _make_source(raw, prog, 'unit6882034')


def emit_crochet(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Crochet output wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'output "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'crochet82034')


wrap = {
    'hue82034': emit_hue,
    'lop82034': emit_lop,
    'ascension82034': emit_ascension,
    'runtime82034': emit_runtime,
    'cvolt82034': emit_cvolt,
    'adib82034': emit_adib,
    'unit6882034': emit_unit68,
    'crochet82034': emit_crochet,
}


# --- Positive controls & negative checks ---

_HUE_CTRL_1 = """\
(do int
    (puts "Hello there")
    (int i)
    (set i (add 1 2 3))
    (if i (do void
        (puts "If works")
    ))
    (printf "%d\\n" i)
    (return i) ; Return i
)
"""

_HUE_CTRL_2 = """\
(do int
    (int n 5)
    (int acc 1)
    (while (gt n 1) (do void
        (set acc (mul acc n))
        (set n (sub n 1))
    ))
    (printf "fact=%d\\n" acc)
    (return 0)
)
"""

_HUE_CTRL_3 = """\
(do int
    (int res (do int
        (int a 10)
        (int b 4)
        (if (eq (mod a b) 2)
            (return (add a (mul b 2)))
            (return 0)
        )
    ))
    (printf "res=%d\\n" res)
    (return 0)
)
"""

_LOP_CTRL_1 = """\
int count = 42
string count
print count + "\\n"

list nums = {1, 2, 3}
nums[0] = 10
print nums[0] + nums[2]
print "\\n"
"""

_LOP_CTRL_2 = """\
int total = 34
int delta = 50
void add(&target, amount) {
    target = target + amount
}
add(total, delta)
print total
print "\\n"

void square(n) {
    return n * n
}
print square(5)
print "\\n"
"""

_LOP_CTRL_3 = """\
struct Inner {
    int value
}
struct Outer {
    Inner nested
}
Outer item
item.nested.value = 42
print item.nested.value
print "\\n"

for int j = 0; j < 6; j = j + 1 {
    if (j == 2) {
        continue
    }
    if (j == 5) {
        break
    }
    print j
}
print "\\n"
"""

_ASC_CTRL_1 = """\
func factorial(n) {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

print("5! =", factorial(5));
"""

_ASC_CTRL_2 = """\
struct Person { name, age, city };
p = new Person;
p.name = "Alice";
p.age = 30;
p.city = "Rome";
print(p.name, "lives in", p.city);

grid = matrix(3, 3, 0);
grid[1, 1] = 99;
print("Center:", grid[1, 1]);
"""

_ASC_CTRL_3 = """\
for (i = 0; i < 4; i += 1) {
    if (i % 2 == 0) {
        print(i, "is even");
    } else {
        print(i, "is odd");
    }
}
try {
    x = 10 / 0;
} catch {
    print("Caught an error!");
}
text = "Hello, World!";
print(substr(text, 0, 5), ord("A"), chr(65));
"""

_RT_CTRL_1 = """\
code = "print({ Hello from text! })"
code()
"""

_RT_CTRL_2 = """\
make_variable = {
    name = arguments[0]
    value = arguments[1]
    [1]$(name) = value
}

make_variable("message", "Hello world!")
print(message)
"""

_RT_CTRL_3 = """\
print = {
    [default]print("LOG: " + arguments[0])
}
print("Hello World!")
print = [default]print
print("Back to normal!")

i = 0
while (i < 3) {
    if (i == 1) {
        print("mid")
    }
    i += 1
}
"""

_CV_CTRL_1 = """\
fun:i32 Main()
{
    let:i32 Num = 5;
    if (Num < 10)
        Out("Less than ten");
    else
        Out("Greater or equal ten");
    return 0;
}
"""

_CV_CTRL_2 = """\
fun:i32 Sum(i32 a, i32 b)
{
    return a + b;
}

fun:i32 Sum(i32 a, i32 b, i32 c)
{
    return a + b + c;
}

fun:i32 Main()
{
    let:i32[5] Arr = [1, 2, 3, 4, 5];
    let:i32 Total = 0;
    for (let:i32 i = 0; i < 5; i++)
        Total += Arr[i];
    Out(Total);
    Out(Sum(Total, 5));
    Out(Sum(1, 2, 3));
    return 0;
}
"""

_CV_CTRL_3 = """\
class Vec2
{
    x: i32;
    y: i32;
};

fun:i32 Main()
{
    let:Vec2 Vec;
    Vec.x = 5;
    Vec.y = 10;
    Out(Vec.x);
    Out(Vec.y);
    return 0;
}
"""

_ADIB_CTRL_1 = """\
function twoSum(nums, target) {
  for (var i = 0; i < nums.len; i++) {
    for (var j = i + 1; j < nums.len; j++) {
      if (nums[i] + nums[j] == target) {
        return [i, j]
      }
    }
  }
  return null
}

const nums = [2, 7, 11, 15]
print(twoSum(nums, 9))
"""

_ADIB_CTRL_2 = """\
function makeCounter() {
  var count = 0
  function increment() {
    count = count + 1
    return count
  }
  return increment
}

const counter = makeCounter()
print(counter())
print(counter())
print(counter())
"""

_ADIB_CTRL_3 = """\
const grid = [[1, 2], [3, 4]]
grid[1][0] = 30
print(grid)

for (var i = 1; i <= 7; i++) {
  if (i % 2 == 0) { continue }
  if (i > 5) { break }
  print(i)
}
print(join(split("a-b-c", "-"), ":"))
"""

_U68_CTRL_1 = """\
-- Standalone user program
/main
    syscall 1 "Hello via TRAP #0!\\n"
    syscall 4 160 100 0x1F
\\
"""

_U68_CTRL_2 = """\
/putc ch.b
    UART_DATA.b <- ch
\\

/main
    D0.b <- 65
    @ D0.b < 68
        call putc D0.b
        D0.b <- D0.b + 1
    ;
    syscall 0 10
\\
"""

_U68_CTRL_3 = """\
/main
    addr.l <- 0x012100
    (addr).b <- 72
    (addr + 1).b <- 105
    (addr + 2).b <- 10
    (addr + 3).b <- 0
    syscall 1 addr
    ? 1 == 1
        syscall 1 "OK\\n"
    ;
\\
"""

_CR_CTRL_1 = """\
//scarf
pattern scarf
color red = #ff0000
motif edge = { sc, dc ^ 2 }
int n = 3
int i

new row in scarf : ch ^ 10
for i from 1 to n :
    new row in scarf : sc, { dc(red), dc } rep 4, edge
end
if rows(scarf) > 3 :
    remove row from scarf
else :
    output "short scarf"
end
output rows(scarf)
output stitches(scarf)
"""

_CR_CTRL_2 = """\
pattern hat
int k = 1
while k <= 3 :
    new row in hat : sc ^ k
    k = k + 1
end
output rows(hat)
output stitches(hat)
"""

_CR_CTRL_3 = """\
pattern bag
color blue = #0000ff
row base = ch ^ 4, dc(blue) ^ 2
add row base to bag
if stitches(bag) < 10 :
    output "small"
else :
    output "large"
end
output stitches(bag)
"""


SPECS = {
    'hue82034': (
        'HUE',
        'HUE pocket Lisp-to-C dialect (do/int/set/add/if/while/puts/printf/return/; comments) / CPython WASI',
        'https://github.com/Not-Nik/HUE',
        [
            (_HUE_CTRL_1, 'Hello there\nIf works\n6\n'),
            (_HUE_CTRL_2, 'fact=120\n'),
            (_HUE_CTRL_3, 'res=18\n'),
        ],
        [
            '(do int (set missing 1))\n',
            '(do int (puts "unclosed)\n',
        ],
    ),
    'lop82034': (
        'language-of-programming',
        'language-of-programming C++ tree-walking interpreter (int/string/list/ref/struct/void &ref/for/while/break/continue/print) / CPython WASI',
        'https://github.com/Denys1209/language-of-programming',
        [
            (_LOP_CTRL_1, '42\n13\n'),
            (_LOP_CTRL_2, '84\n25\n'),
            (_LOP_CTRL_3, '42\n0134\n'),
        ],
        [
            'bool ok\n',
            'int x = 1\ny = 2\n',
        ],
    ),
    'ascension82034': (
        'ascension',
        'Ascension C-like dynamic language (func/struct/new/matrix/if/for/while/switch/try-catch/substr/ord/chr/print) / CPython WASI',
        'https://github.com/edefede/ascension',
        [
            (_ASC_CTRL_1, '5! = 120\n'),
            (_ASC_CTRL_2, 'Alice lives in Rome\nCenter: 99\n'),
            (_ASC_CTRL_3, '0 is even\n1 is odd\n2 is even\n3 is odd\nCaught an error!\nHello 65 A\n'),
        ],
        [
            'throw "boom";\n',
            'print(missing_var);\n',
        ],
    ),
    'runtime82034': (
        'RUNTIME',
        'RUNTIME dynamic self-modifying language ({} code/text blocks/arguments/[1]$(name)/[default]/code()/if/while/print) / CPython WASI',
        'https://github.com/Mikuel210/RUNTIME',
        [
            (_RT_CTRL_1, 'Hello from text!\n'),
            (_RT_CTRL_2, 'Hello world!\n'),
            (_RT_CTRL_3, 'LOG: Hello World!\nBack to normal!\nmid\n'),
        ],
        [
            'print(unknown_ident)\n',
            'if (true) {\n    print("unclosed")\n',
        ],
    ),
    'cvolt82034': (
        'CVolt',
        'CVolt statically-typed embedded scripting language (let:<type>/fun:<type>/overloads/class/arrays/for/while/if/Out) / CPython WASI',
        'https://github.com/BohdanYehorov/CVolt',
        [
            (_CV_CTRL_1, 'Less than ten\n'),
            (_CV_CTRL_2, '15\n20\n6\n'),
            (_CV_CTRL_3, '5\n10\n'),
        ],
        [
            'fun:i32 Helper() { return 1; }\n',
            'fun:i32 Main() { let:const i32 x = 1; x = 2; return 0; }\n',
        ],
    ),
    'adib82034': (
        'adib-lang',
        'Adib Lang JS-flavored scripting language (var/const/function/closures/arrays/.len/for/while/break/continue/stdlib/print) / CPython WASI',
        'https://github.com/adibfahimi/adib-lang',
        [
            (_ADIB_CTRL_1, '[0, 1]\n'),
            (_ADIB_CTRL_2, '1\n2\n3\n'),
            (_ADIB_CTRL_3, '[[1, 2], [30, 4]]\n1\n3\n5\na:b:c\n'),
        ],
        [
            'const x = 1\nx = 2\n',
            'if (1) { print("bad bool") }\n',
        ],
    ),
    'unit6882034': (
        'unit-68',
        'UNIT-68 HUM bare-metal Motorola 68000 language (/name/.b/.w/.l/<-/@ loop/? cond/call/syscall 0 putc/syscall 1 puts) / CPython WASI',
        'https://github.com/himdid/unit-68',
        [
            (_U68_CTRL_1, 'Hello via TRAP #0!\n'),
            (_U68_CTRL_2, 'ABC\n'),
            (_U68_CTRL_3, 'Hi\nOK\n'),
        ],
        [
            '/helper\n    syscall 1 "no main"\n\\\n',
            '/main\n    syscall 99\n\\\n',
        ],
    ),
    'crochet82034': (
        'crochet-mini-lang',
        'CROCHET-MINI-LANG crochet pattern DSL (pattern/color/motif/stitches/rep/^/new-add-remove row/rows/stitches/for/while/if/output) / CPython WASI',
        'https://github.com/BalaciSofia/crochet-mini-lang',
        [
            (_CR_CTRL_1, '3\n34\n'),
            (_CR_CTRL_2, '3\n6\n'),
            (_CR_CTRL_3, 'small\n6\n'),
        ],
        [
            'pattern p\nnew row in p : dc(missing_color)\n',
            'pattern p\nremove row from p\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82034a.py', k], tests, ref)
