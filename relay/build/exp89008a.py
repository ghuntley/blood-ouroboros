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
        tag = '~T%d~' % i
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


def emit_goemonsrc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'goemonsrc89008')


def emit_arise(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Arise wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'arise89008')


wrap = {
    'goemonsrc89008': emit_goemonsrc,
    'arise89008': emit_arise,
}


_GOEMON_CTRL_1 = """\
function int fib(int n) {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

print "Hello, World!\\n";
print fib(10);
print "\\n";
"""

_GOEMON_CTRL_2 = """\
int[5] numbers;
for (int i = 0; i < 5; i++) {
    numbers[i] = i * 10;
}
for (int i = 0; i < 5; i++) {
    print numbers[i];
    print "\\n";
}
"""

_GOEMON_CTRL_3 = """\
str[2] words;
words[0] = "hello";
words[1] = "world";
bool done = true;

print words[0];
print " ";
print words[1];
print "\\n";
print done;
print "\\n";
"""

_GOEMON_CTRL_4 = """\
int sum = 0;
int k = 0;
while (k < 10) {
    k++;
    if (k == 2 || k == 4) {
        continue;
    }
    if (k == 7) {
        break;
    }
    sum = sum + k;
}
print sum;
print "\\n";
"""

_ARISE_CTRL_1 = """\
let name = "Arise";
fn greet(who) {
  return "hello, " + who + "!";
}
print(greet(name));

for (let i = 0; i < 3; i += 1) {
  if (i % 2 == 0) { print(i, "is even"); }
  else { print(i, "is odd"); }
}
"""

_ARISE_CTRL_2 = """\
let scores = [10, 20, 30];
scores.push(40);
let doubled = scores.map(fn(x) { return x * 2; });
print(doubled.join(","));

let player = { name: "hero", hp: 100 };
player.hp -= 25;
print(player.name, "has", player.hp, "hp");
"""

_ARISE_CTRL_3 = """\
fn counter() {
  let n = 0;
  return fn() { n += 1; return n; };
}
let next = counter();
print(next(), next(), next());
"""

_ARISE_CTRL_4 = """\
let nums = range(1, 8);
let evens = nums.filter(fn(x) { return x % 2 == 0; });
let total = evens.reduce(fn(acc, x) { return acc + x; }, 0);
print("sum=" + str(total), "Arise".upper());
"""

SPECS = {
    'goemonsrc89008': (
        'goemon-src',
        'Goemon statically-typed stack-VM language (int/str/bool, fixed arrays, if/else, while/for, break/continue, typed functions/recursion, print) / QuickJS WASI',
        'https://github.com/yu-corder/goemon-src',
        [
            (_GOEMON_CTRL_1, 'Hello, World!\n55\n'),
            (_GOEMON_CTRL_2, '0\n10\n20\n30\n40\n'),
            (_GOEMON_CTRL_3, 'hello world\ntrue\n'),
            (_GOEMON_CTRL_4, '15\n'),
        ],
        [
            'int x = "bad";\nprint x;\n',
            'print missing_var;\n',
            'break;\n',
        ],
    ),
    'arise89008': (
        'Arise',
        'Arise dynamically-typed C/JS-flavored language (let/fn closures, lists, maps, compound assign, for/while/if, list/string/map methods, print) / QuickJS WASI',
        'https://github.com/GaganMishra305/Arise',
        [
            (_ARISE_CTRL_1, 'hello, Arise!\n0 is even\n1 is odd\n2 is even\n'),
            (_ARISE_CTRL_2, '20,40,60,80\nhero has 75 hp\n'),
            (_ARISE_CTRL_3, '1 2 3\n'),
            (_ARISE_CTRL_4, 'sum=12 ARISE\n'),
        ],
        [
            'print(missing_var);\n',
            'let x = 1 / 0;\n',
            'break;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp89008a_{k}.js'], tests, ref)
