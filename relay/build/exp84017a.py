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


def emit_hayago(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('hayago wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'echo("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'hayago84017')


def emit_imulang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('iMulang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'bhan("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'imulang84017')


def emit_platypar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"'
    return _make_source(raw, prog, 'platypar84017')


def emit_vii(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'put "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'vii84017')


def emit_chui(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('chui wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'chui84017')


def emit_vigscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print!("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'vigscript84017')


wrap = {
    'hayago84017': emit_hayago,
    'imulang84017': emit_imulang,
    'platypar84017': emit_platypar,
    'vii84017': emit_vii,
    'chui84017': emit_chui,
    'vigscript84017': emit_vigscript,
}


# --- Positive controls ---

_HAYAGO_CTRL_1 = """\
proc hello(target: string) {
  echo("Hello, " & target)
}

hello("Nim users")

iterator items[T](list: seq[T]) -> T {
  var len = list.len
  for i in 0..<len {
    yield list[i]
  }
}

let features = ["simple", "sound", "fast", "concurrent", "embeddable"]

var message = "hayago is a "
var i = 0
for x in features.items {
  message.add(x)
  if i != features.len - 1 {
    message.add(", ")
  }
  i = i + 1
}
message.add(" scripting language")
echo(message)
"""

_HAYAGO_CTRL_2 = """\
proc classify(n: int) -> string {
  if n < 0 {
    return "neg"
  } elif n == 0 {
    return "zero"
  } else {
    return "pos"
  }
}

var k = 0
var acc = 0
while k < 5 {
  acc = acc + k
  k = k + 1
}
echo(classify(-2) & ":" & classify(0) & ":" & classify(acc))
"""

_HAYAGO_CTRL_3 = """\
proc fib(n: int) -> int {
  if n <= 1 {
    return n
  }
  return fib(n - 1) + fib(n - 2)
}

let nums: seq[int] = [5, 6, 7]
var out = ""
for x in nums {
  out.add("" & fib(x) & " ")
}
echo(out & "len=" & nums.len)
"""

_HAYAGO_CTRL_4 = """\
# Generic sum via iterator and boolean logic
iterator evens(limit: int) -> int {
  for n in 0..limit {
    if n % 2 == 0 and not (n == 0) {
      yield n
    }
  }
}

var total = 0
for v in evens(8) {
  total = total + v
}
echo("total=" & total)
"""

_IMULANG_CTRL_1 = """\
$ Nepali-slang language test $
thoos add = kaam_gar(x, y) {
    patha x + y;
};
thoos score = add(19, 23);
yedi (score > 45) {
    bhan("high");
} nabhae (score == 42) {
    bhan("exact");
} natra {
    bhan("low");
}
"""

_IMULANG_CTRL_2 = """\
thoos i = 0;
thoos sum = 0;
jaba_samma (i < 5) {
    sum = sum + i;
    i = i + 1;
}
thoos prod = 1;
ghuma (thoos k = 1; k <= 4; k = k + 1) {
    prod = prod * k;
}
thoos ok = sacho && !jhut;
bhan(sum, prod, ok);
"""

_IMULANG_CTRL_3 = """\
thoos myarr = [10, 20, 30];
khaad(myarr, 40);
thoos popped = udaa(myarr, 1);
thoos neg = -17;
bhan(lambai(myarr), popped, abs(neg), myarr);
"""

_IMULANG_CTRL_4 = """\
thoos country_codes = { "NP": "+977", "IN": "+91" };
thoos apply = kaam_gar(f, v) {
    patha f(v);
};
thoos dbl = kaam_gar(n) {
    patha n * 2;
};
bhan(country_codes["NP"], apply(dbl, 21));
"""

_PLATYPAR_CTRL_1 = "23+4*"
_PLATYPAR_CTRL_2 = "#10#A+"
_PLATYPAR_CTRL_3 = '"Hello, "\'w"orld!"++'
_PLATYPAR_CTRL_4 = "#1zU;2*#1y2+"

_VII_CTRL_1 = """\
do fizzbuzz n
  while n Lte 15
    if n % 15 == 0
      "fizzbuzz"
    else if n % 3 == 0
      "fizz"
    else if n % 5 == 0
      "buzz"
    else
      n
    n = n + 1

fizzbuzz 12
"""

_VII_CTRL_2 = """\
#{ Block comment
   testing stack_alloc and put }#
buf u8[8] = stack_alloc
buf at 0 = 86
buf at 1 = 105
buf at 2 = 105
put chr(buf at 0)
put chr(buf at 1)
put chr(buf at 2)
put "\\n"
"""

_VII_CTRL_3 = """\
LIMIT = 10
y i32 = 42
z = 3.9 -> i32
xs = list 2 4 6
sum = 0
for x in xs
  sum = sum + x
if sum Gte LIMIT and not false
  put tostr(y) + ":" + tostr(z) + ":" + tostr(sum) + "\\n"
"""

_VII_CTRL_4 = """\
do greet name
  -> "hi " + trim(name)

d = dict "a" 1 "b" 2
set d "c" 3
parts = split(replace("x-y-z", "-", ","), ",")
put greet("  vii  ") + ":" + tostr(key d "c") + ":" + tostr(len parts) + "\\n"
"""

_CHUI_CTRL_1 = """\
let fibonacci = func(x) {
    if (x == 0) {
        return 0;
    } else {
        if (x == 1) {
            return 1;
        } else {
            fibonacci(x - 1) + fibonacci(x - 2);
        }
    }
};

puts(fibonacci(10));
"""

_CHUI_CTRL_2 = """\
let cyrus = { name: "Cyrus", age: 26 };
let nums = [10, 20, 30];
let extended = push(nums, 40);
puts(cyrus("name"));
puts(cyrus["age"]);
puts(len(extended), first(extended), first(rest(extended)));
"""

_CHUI_CTRL_3 = """\
let applyFunc = func(f, x) {
    return f(f(x));
};
let addOne = func(x) {
    x + 1;
};
let makeAdder = func(base) {
    func(x) { base + x; };
};
let addTen = makeAdder(10);
puts(applyFunc(addOne, 5));
puts(addTen(32));
"""

_CHUI_CTRL_4 = """\
let reverse = macro(a, b) { quote(unquote(b) - unquote(a)); };
let evalSecondArg = macro(a, b) { quote(unquote(b)) };
puts(reverse(2 + 2, 10 - 5));
evalSecondArg(puts("not printed"), puts("printed"));
"""

_VIG_CTRL_1 = """\
let x = 5;
let y;
y = 12;
let mut a;
let mut b;
a = b = 3;
const PI = 3.14;
print!(x, y, a + b, PI, "\\n");
"""

_VIG_CTRL_2 = """\
func add(a, b) {
    ret a + b;
}

func mul_implicit(a, b) {
    a * b
}

let v = add(2, 3);
if v == 5 {
    if v > 3 {
        print!("success:", mul_implicit(v, 4), "\\n");
    } else {
        print!("failure\\n");
    }
}
"""

_VIG_CTRL_3 = """\
let arr1 = Array::from(1, 3, 5);
let arr2 = [7, 9];
let all = Array::concat(arr1, arr2);
let empty = Array::new(2);
for let i in all {
    print!(i);
}
print!(":", 5 in all, 2 in all, Array::has(all, 7), empty[0], "\\n");
"""

_VIG_CTRL_4 = """\
let obj = {
    bar: {
        foo: 5
    },
    fizz: 10
};
let s = "vig" + "script";
print!(s, obj::bar::foo + obj::fizz, "\\n");
"""


SPECS = {
    'hayago84017': (
        'hayago',
        'hayago Nim-inspired statically-typed scripting language (proc/iterator/yield/let/var/seq[T]/for-in/0..</UFCS/echo) / CPython WASI',
        'https://github.com/liquidev/hayago',
        [
            (
                _HAYAGO_CTRL_1,
                'Hello, Nim users\nhayago is a simple, sound, fast, concurrent, embeddable scripting language\n',
            ),
            (_HAYAGO_CTRL_2, 'neg:zero:pos\n'),
            (_HAYAGO_CTRL_3, '5 8 13 len=3\n'),
            (_HAYAGO_CTRL_4, 'total=20\n'),
        ],
        [
            'let x = 1\nx = 2\n',
            'yield 10\n',
            'var n: int = "wrong"\n',
        ],
    ),
    'imulang84017': (
        'iMulang',
        'iMulang Nepali-slang dynamically-typed language (thoos/kaam_gar/patha/yedi-nabhae-natra/jaba_samma/ghuma/bhan) / CPython WASI',
        'https://github.com/UdeshyaDhungana/iMulang',
        [
            (_IMULANG_CTRL_1, 'exact\n'),
            (_IMULANG_CTRL_2, '10 24 sacho\n'),
            (_IMULANG_CTRL_3, '3 20 17 [10, 30, 40]\n'),
            (_IMULANG_CTRL_4, '+977 42\n'),
        ],
        [
            'patha 5;\n',
            'thoos m = { 1: "bad" };\n',
            'bhan(missing_var);\n',
        ],
    ),
    'platypar84017': (
        'PlatyPar',
        'PlatyPar stack-based postfix golfing language (single-digit & base-60 # literals, \'char/"string", implicit stack I/O) / CPython WASI',
        'https://github.com/cyoce/PlatyPar',
        [
            (_PLATYPAR_CTRL_1, '20'),
            (_PLATYPAR_CTRL_2, '70'),
            (_PLATYPAR_CTRL_3, 'Hello, world!'),
            (_PLATYPAR_CTRL_4, '103'),
        ],
        [
            '',
            '1+',
            '12@',
        ],
    ),
    'vii84017': (
        'vii',
        'Vii indentation-based gradually-typed scripting language (do/->/if-else if/while/for-in/stack_alloc/at/put/implicit print) / CPython WASI',
        'https://github.com/alonsovm44/vii',
        [
            (_VII_CTRL_1, 'fizz\n13\n14\nfizzbuzz\n'),
            (_VII_CTRL_2, 'Vii\n'),
            (_VII_CTRL_3, '42:3:12\n'),
            (_VII_CTRL_4, 'hi vii:true:3\n'),
        ],
        [
            'CONST = 5\nCONST = 6\n',
            'buf u8[2] = stack_alloc\nbuf at 2 = 65\n',
            'x u8 = 300\n',
        ],
    ),
    'chui84017': (
        'chui',
        'Chui functional language with func closures, { k: v } hashes, callable h("k") lookup, quote/unquote/macro, and puts() / CPython WASI',
        'https://github.com/Cyrus-0101/chui',
        [
            (_CHUI_CTRL_1, '55\n'),
            (_CHUI_CTRL_2, 'Cyrus\n26\n4\n10\n20\n'),
            (_CHUI_CTRL_3, '7\n42\n'),
            (_CHUI_CTRL_4, '1\nprinted\n'),
        ],
        [
            'puts(not_defined);\n',
            'puts(10 / 0);\n',
            'let m = macro(x) { 42 };\nm(1);\n',
        ],
    ),
    'vigscript84017': (
        'vigscript',
        'VigScript Rust-inspired scripting language (let/let mut/const/func/ret/for-let-in/objects ::/Array::*/in/print!) / CPython WASI',
        'https://github.com/Vigintillionn/vigscript',
        [
            (_VIG_CTRL_1, '5 12 6 3.14 \n'),
            (_VIG_CTRL_2, 'success: 20 \n'),
            (_VIG_CTRL_3, '13579: 5 Null true Null \n'),
            (_VIG_CTRL_4, 'vigscript 15 \n'),
        ],
        [
            'let x = 5;\nx = 10;\n',
            'const pi = 3.14;\n',
            'let y;\ny = 1;\ny = 2;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84017a.py', k], tests, ref)
