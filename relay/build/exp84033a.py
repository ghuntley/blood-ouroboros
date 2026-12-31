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


def _escape_html_attr(s):
    return (
        s.replace('&', '&amp;')
        .replace('"', '&quot;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
    )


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


def emit_gob(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('gob wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'gob84033')


def emit_htmlpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '<let t="' + _escape_html_attr(left) + D + _escape_html_attr(right) + '"><v $t></v></let>'
    return _make_source(raw, prog, 'htmlpl84033')


def emit_csunflower(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'put("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'csunflower84033')


def emit_drivelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("{}", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'drivelang84033')


def emit_risa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'risa84033')


wrap = {
    'gob84033': emit_gob,
    'htmlpl84033': emit_htmlpl,
    'csunflower84033': emit_csunflower,
    'drivelang84033': emit_drivelang,
    'risa84033': emit_risa,
}


_GOB_CTRL_1 = """\
# examples/sum.gob
4 5 +
"""

_GOB_CTRL_2 = """\
# examples/factorialDefs.gob
fact: 1 - isZero [drop] [dup dig * swap fact] branch apply
isZero: dup 0 =

1 7 dup fact
"""

_GOB_CTRL_3 = """\
sq: dup *
sumsq: sq swap sq +

3 4 sumsq
"""

_GOB_CTRL_4 = """\
"Gob-" "Lang" concat
"""


_HTMLPL_CTRL_1 = """\
<let s=hello n=4 b=true v=$s>
 <p>String: <v $s></v></p>
 <p>Number: <v $n></v></p>
 <p>Boolean: <v $b></v></p>
 <p>Variable: <v $v></v></p>
</let>
"""

_HTMLPL_CTRL_2 = """\
<defn calc-is-mod i n>
  <do push $i></do>
  <do push $n></do>
  <do rem></do>
  <do push 0></do>
  <do eq></do>
</defn>

<defn fizzbuzz from to>
  <do range $from $to></do>
  <do set nums></do>
  <for i in $nums>
    <do calc-is-mod $i 3></do>
    <do set isMod3></do>
    <nb>i = <v $i></v></nb>

    <do calc-is-mod $i 4></do>
    <do set isMod4></do>

    <do push $isMod3></do>
    <do push $isMod4></do>
    <do and></do>
    <do set isMod3AndMod4></do>

    <cond>
      <if $isMod3AndMod4><p>FizzBuzz</p></if>
      <if $isMod3><p>Fizz</p></if>
      <if $isMod4><p>Buzz</p></if>
      <else><p><v $i></v></p></else>
    </cond>
  </for>
</defn>

<do fizzbuzz 1 12></do>
"""

_HTMLPL_CTRL_3 = """\
<defn add-one x>
  <do push $x></do>
  <do inc></do>
</defn>

<defn apply-op fn val>
  <do $fn $val></do>
</defn>

<do apply-op add-one 41></do>
<do set ans></do>
<p>ans=<v $ans></v></p>
"""

_HTMLPL_CTRL_4 = """\
<do range 1 5></do>
<do set xs></do>
<do push 0></do>
<do set acc></do>
<for k in $xs>
  <do push $acc></do>
  <do push $k></do>
  <do add></do>
  <do set acc></do>
</for>
<p><v $acc></v></p>
"""


_SUNFLOWER_CTRL_1 = """\
fun tower_of_hanoi (n, source, auxiliary, target)
    if n == 1
        putln("Move disk 1 from " + source + " to " + target)
        return 0
    tower_of_hanoi(n - 1, source, target, auxiliary)
    put ("Move disk ")
    put (n)
    putln (" from " + source + " to " + target)
    tower_of_hanoi(n - 1, auxiliary, source, target)

n = 3
tower_of_hanoi(n, 'A', 'B', 'C')
"""

_SUNFLOWER_CTRL_2 = """\
fun fib(k)
    if k < 2
        return k
    return fib(k - 1) + fib(k - 2)

i = 0
while i < 7
    put(fib(i))
    if i < 6
        put(",")
    i = i + 1
putln("")
"""

_SUNFLOWER_CTRL_3 = """\
fun classify(x)
    if x < 0
        return "neg"
    elif x == 0
        return "zero"
    else
        return "pos"

putln(classify(-5) + ":" + classify(0) + ":" + classify(9))
"""

_SUNFLOWER_CTRL_4 = """\
# sum odd numbers under 10
total = 0
n = 1
while n < 10
    if n % 2 == 1
        total = total + n
    n = n + 1
putln("sum=" + str(total))
"""


_DRIVE_CTRL_1 = """\
import std::core;

fn clamp_and_scale(val, scale, max_val) {
    let scaled = val * scale;
    if scaled > max_val {
        return max_val;
    } elif scaled < 0 {
        return 0;
    } else {
        return scaled;
    }
}

fn sum_factors(n) {
    let total = 0;
    for i in 1..n {
        total = total + i;
    }
    return total;
}

gain = clamp_and_scale(15, 2.0, 50);
factor = sum_factors(5);
print("gain={} factor={}\\n", gain, factor);
"""

_DRIVE_CTRL_2 = """\
filter brighten(amount) {
    r = clamp(r + amount, 0, 255);
    g = clamp(g + amount, 0, 255);
    b = clamp(b + amount, 0, 255);
}

filter warm_vintage(amount, warmth) {
    brighten(amount);
    r = clamp(r + warmth, 0, 255);
    b = clamp(b - warmth * 0.5, 0, 255);
}

img = blank(4, 4);
out = img -> warm_vintage(20, 10)[0..2, 0..2] -> resize(8, 6);
print(f"size={out.width}x{out.height}\\n");
"""

_DRIVE_CTRL_3 = """\
kernel identity = [
    [0, 0, 0],
    [0, 1, 0],
    [0, 0, 0]
];

img = blank(5, 5);
res = img -> identity() -> crop(1, 1, 3, 2);
dist = sqrt(pow(3.0, 2.0) + pow(4.0, 2.0));
print(f"crop={res.width}x{res.height} dist={dist:.2f}\\n");
"""

_DRIVE_CTRL_4 = """\
for i in 0..6..2 {
    print(f"f_{i:03} ");
}
print("\\n");
"""


_RISA_CTRL_1 = """\
function makeAdder(x) => (y) => x + y;
var add10 = makeAdder(10);
var arr = [1, 2, 3, 4];
var sum = 0;
for (var i = 0; i < len(arr); i = i + 1) {
    sum = sum + add10(arr[i]);
}
println("sum=" + str(sum));
"""

_RISA_CTRL_2 = """\
function fact(n) {
    if (n <= 1) return 1;
    return n * fact(n - 1);
}
var a = 5;
var tag = (a > 3) ? "big" : "small";
println(tag, fact(a));
"""

_RISA_CTRL_3 = """\
var x = 1;
var out = 0;
while (x < 10) {
    x = x + 1;
    if (x % 2 == 0) continue;
    if (x > 7) break;
    out = out + x;
}
var flags = (12b | 3b) & 15;
println(out, flags, (1 << 4) >> 1);
"""

_RISA_CTRL_4 = """\
var f = 2.5f;
var g = f * 2.0;
var msg = "ok";
print(msg + ":" + str(g) + "\\n");
"""


SPECS = {
    'gob84033': (
        'gob',
        'Gob stack-based concatenative language (ints, strings, bools, quotations [...], defs name: body, dup/drop/swap/dig/branch/apply, # comments) / CPython WASI',
        'https://github.com/isaacvando/gob',
        [
            (_GOB_CTRL_1, '9\n'),
            (_GOB_CTRL_2, '5040\n'),
            (_GOB_CTRL_3, '25\n'),
            (_GOB_CTRL_4, 'Gob-Lang\n'),
        ],
        [
            '4 +\n',
            'unknown_word\n',
            '"unterminated\n',
        ],
    ),
    'htmlpl84033': (
        'HTML-is-a-Programming-Language',
        'HTML-is-a-Programming-Language stack/tag hybrid (<let>, <v>, <cond>, <if>, <else>, <for>, <defn>, <do>, <nb>, $var bindings) / CPython WASI',
        'https://github.com/lucthienphong1120/HTML-is-a-Programming-Language',
        [
            (_HTMLPL_CTRL_1, 'String: hello\nNumber: 4\nBoolean: true\nVariable: hello\n'),
            (_HTMLPL_CTRL_2, '1\n2\nFizz\nBuzz\n5\nFizz\n7\nBuzz\nFizz\n10\n11\nFizzBuzz\n'),
            (_HTMLPL_CTRL_3, 'ans=42\n'),
            (_HTMLPL_CTRL_4, '15\n'),
        ],
        [
            '<let x=1><v $missing></v></let>',
            '<let x=1><p>unclosed',
            'not html tags at all',
        ],
    ),
    'csunflower84033': (
        'csunflower',
        'Sunflower (csunflower) Python-inspired indentation language (fun, return, if/elif/else, while, arithmetic/string concat, put/putln, # comments) / CPython WASI',
        'https://github.com/shrehanrajsingh/csunflower',
        [
            (
                _SUNFLOWER_CTRL_1,
                'Move disk 1 from A to C\n'
                'Move disk 2 from A to B\n'
                'Move disk 1 from C to B\n'
                'Move disk 3 from A to C\n'
                'Move disk 1 from B to A\n'
                'Move disk 2 from B to C\n'
                'Move disk 1 from A to C\n',
            ),
            (_SUNFLOWER_CTRL_2, '0,1,1,2,3,5,8\n'),
            (_SUNFLOWER_CTRL_3, 'neg:zero:pos\n'),
            (_SUNFLOWER_CTRL_4, 'sum=25\n'),
        ],
        [
            'putln(missing_var)\n',
            'fun bad(\n    putln(1)\n',
            'x = 1 / 0\n',
        ],
    ),
    'drivelang84033': (
        'DriveLang',
        'DriveLang media-pipeline DSL (fn, filter, kernel, -> pipelines, spatial masks, if/elif/else, for ranges, f-strings, math built-ins, print) / CPython WASI',
        'https://github.com/KartikeyaIO/DriveLang',
        [
            (_DRIVE_CTRL_1, 'gain=30 factor=10\n'),
            (_DRIVE_CTRL_2, 'size=8x6\n'),
            (_DRIVE_CTRL_3, 'crop=3x2 dist=5.00\n'),
            (_DRIVE_CTRL_4, 'f_000 f_002 f_004 \n'),
        ],
        [
            'print(unknown_var);\n',
            'x = 1 + ;\n',
            'import std::nonexistent;\n',
        ],
    ),
    'risa84033': (
        'risa',
        'Risa embeddable scripting language (function/lambda =>, var, if/else/while/for, arrays, ternary/bitwise/logical ops, byte/int/float/string, print/println) / CPython WASI',
        'https://github.com/exom-dev/risa',
        [
            (_RISA_CTRL_1, 'sum=50\n'),
            (_RISA_CTRL_2, 'big 120\n'),
            (_RISA_CTRL_3, '15 15 8\n'),
            (_RISA_CTRL_4, 'ok:5.0\n'),
        ],
        [
            'var x = unknown_id;\n',
            'var a = [1, 2]; print(a[9]);\n',
            'var z = 1 / 0;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84033a.py', k], tests, ref)
