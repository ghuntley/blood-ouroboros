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


def _escape_cspl(s):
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


def emit_cspl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print["' + _escape_cspl(left) + D + _escape_cspl(right) + '"];\n'
    return _make_source(raw, prog, 'cspl92020')


wrap = {
    'cspl92020': emit_cspl,
}


_CSPL_CTRL_1 = """\
// Functions, defaults, named args, # chaining, and string operations
BASEVAL = 5;
x = BASEVAL;
x--;
x += 1;

func greet[who, prefix="Hello", punct="!"]:
  exit prefix + ", " + who + punct;

func double[]:
  exit this * 2;

fn_quad = fn[n]{n * 4};
msg = "Hi my name is MrH.";
clean = msg - ".";
parts = clean / " ";

println[greet["CSPL", punct="?"]];
println[greet["World", prefix="Yo"]];
println[x#double[]#double[]];
println[fn_quad[3]];
println[parts * "|"];
"""

_CSPL_CTRL_2 = """\
/* Arrays, slicing, push/pull, map, where, and loop iterators */
a = new [1, 2, 4, 8];
println[a[-1]];
println[a[0..2] * ","];
println[a[3, 0] * ","];
println[a[new [0, -1]] * "-"];

q = $[10, 20];
q <- 30;
q -> head;
println[head + ":" + (q * ",") + ":" + q[]];

nums = new [3, 1, 4, 2];
mapped = nums#map[fn[v, i, arr]{v + i}];
filtered = nums where fn[e]{e >= 3};
nums#sort[];
println[mapped * ","];
println[filtered * ","];
println[nums * ","];

acc = 0;
loop let v in 1..4:
  acc += v;
println[acc];
"""

_CSPL_CTRL_3 = """\
// Objects, # property access, JSON, case, if/else, loop/else, prev/else
obj = new {a=1, b=2};
obj#c = 3;
merged = obj + ${d=4};
println[merged#a + ":" + merged["d"] + ":" + merged[]];
println[(merged ? 3) + ":" + (merged#keys[] * ",")];

parsed = new {}#fromJSON["{'x':5,'y':9}"];
println[parsed#x + parsed#y];

v = case 5:
  3, "hello";
  5, "world";
  7, "earth";
println[v];

flag = false;
if flag:
  println["no"];
else 2 == 2:
  println["mid"];
else:
  println["end"];

loop false:
  println["never"];
else:
  println["loop-else"];

j = 0;
println[else];
j = 42;
println[prev];
"""

_CSPL_CTRL_4 = """\
// Arithmetic, round ~, bitwise/shift, type ops, escapes, and raw print
n = 5.72;
println[(n~) + ":" + (2 ** 5) + ":" + (true ^^ false) + ":" + (true ^^ true)];
println[(1 << 4) + ":" + (32 >> 2) + ":" + clamp[15, 0, 10]];
println[(56 is NUMBER) + ":" + ((56 as STRING) is STRING)];
print["A\\tB\\n\\"C\\"\\\\D\\n"];
"""


SPECS = {
    'cspl92020': (
        'cspl',
        'Compact Script Programming Language v4.2.1 (func/exit, fn lambdas, # chaining & methods, new/$ arrays/objects & slicing, <-/->/~/is/as/where, if/loop/case/prev/else, print/println) / CPython WASI',
        'https://github.com/mrh0/cspl',
        [
            (_CSPL_CTRL_1, 'Hello, CSPL?\nYo, World!\n20\n12\nHi|my|name|is|MrH\n'),
            (_CSPL_CTRL_2, '8\n1,2,4\n8,4,2,1\n1-8\n10:20,30:2\n3,2,6,5\n3,4\n1,2,3,4\n10\n'),
            (_CSPL_CTRL_3, '1:4:4\ntrue:a,b,c,d\n14\nworld\nmid\nloop-else\ntrue\n42\n'),
            (_CSPL_CTRL_4, '6.0:32:true:false\n16:8:10\ntrue:true\nA\tB\n"C"\\D\n'),
        ],
        [
            'print[missingVar];\n',
            'MAXVAL = 10;\nMAXVAL = 20;\n',
            'x = 10 / 0;\nprint[x];\n',
            'assert false;\n',
            'print["bad\\q"];\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'cspl92020': ['/tools/exp92020a.py', '/tools/lang_cspl.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92020a.py', k], tests, ref)
