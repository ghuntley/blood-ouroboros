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


def _is_roblang_safe(ch):
    o = ord(ch)
    return 32 <= o < 127 and ch not in ('"', '\\')


def _emit_roblang_segment(s, out):
    i = 0
    n = len(s)
    while i < n:
        if _is_roblang_safe(s[i]):
            j = i + 1
            while j < n and _is_roblang_safe(s[j]):
                j += 1
            out.append('printf("%s", "' + s[i:j] + '");\n')
            i = j
        else:
            out.append(f'printf("%c", {ord(s[i])});\n')
            i += 1


def emit_roblang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    # Find maximal safe suffix of left and safe prefix of right around D
    li = len(left)
    while li > 0 and _is_roblang_safe(left[li - 1]):
        li -= 1
    ri = 0
    while ri < len(right) and _is_roblang_safe(right[ri]):
        ri += 1
    out = []
    _emit_roblang_segment(left[:li], out)
    out.append('printf("%s", "' + left[li:] + D + right[:ri] + '");\n')
    _emit_roblang_segment(right[ri:], out)
    return _make_source(raw, ''.join(out), 'roblang92005')


def _escape_rtfl(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def emit_rtfl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    out = []
    if '\n' in left:
        prefix_lines, left_tail = left.rsplit('\n', 1)
        for line in prefix_lines.split('\n'):
            out.append('println("' + _escape_rtfl(line) + '")\n')
    else:
        left_tail = left
    if '\n' in right:
        right_head, suffix_rest = right.split('\n', 1)
        out.append('println("' + _escape_rtfl(left_tail) + D + _escape_rtfl(right_head) + '")\n')
        if suffix_rest:
            parts = suffix_rest.split('\n')
            for line in parts[:-1]:
                out.append('println("' + _escape_rtfl(line) + '")\n')
            if parts[-1]:
                out.append('print("' + _escape_rtfl(parts[-1]) + '")\n')
    else:
        out.append('print("' + _escape_rtfl(left_tail) + D + _escape_rtfl(right) + '")\n')
    return _make_source(raw, ''.join(out), 'rtfl92005')


wrap = {
    'roblang92005': emit_roblang,
    'rtfl92005': emit_rtfl,
}


_ROBLANG_CTRL_1 = """\
# Functions, expressions, and if/while control structures #
String = u8*;

buildGreet = (age: i32): String -> {
  return(if(age >= 18, "Hello", "Wassup"));
};

hello = (name: String, age: i32) -> {
  printf("%s %s\\n", buildGreet(age), name);
};

hello("Ada", 21);
hello("Bob", 16);

i: i32 = 0;
acc: i32 = 0;
while(() -> { i < 5; }, () -> {
  acc += i;
  i++;
});
printf("sum=%d\\n", acc);
"""

_ROBLANG_CTRL_2 = """\
# Structs, member methods, and enums #
String = u8*;

NodeType = { Function, Variable, Number };

Person = { name: String, age: u8 };
Person.greet = (p: Person) -> {
  printf("Hi, %s (%d)!\\n", p.name, p.age);
};
Person = (name: String, age: u8): Person -> {
  return({ name, age });
};

john = Person("John", 37);
john.greet();

a: { brand: String, model: String } = { "Tesla", "Model 3" };
puts(a.brand);
printf("enum=%d\\n", NodeType.Number);
"""

_ROBLANG_CTRL_3 = """\
# Pointers, memory indexing, bitwise, and logic operators #
x: i32 = 10;
px: i32* = &x;
*px = 25;
printf("x=%d\\n", x);

arr: i32* = malloc(4 * sizeof(i32));
arr[0] = 0x10;
arr[1] = 0b1010;
arr[2] = 0d14;
printf("%d %d %d\\n", arr[0], arr[1], arr[2]);

bits: i32 = (0b1100 & 0b1010) | 0b0001;
xorv: i32 = 1 ^^ 0;
printf("bits=%d xor=%d\\n", bits, xorv);
"""

_ROBLANG_CTRL_4 = """\
# Operator overloading, prefix/postfix ops, and multiline string literals #
Pair = { x: i32, y: i32 };
Pair + Pair = (a, b): Pair -> {
  return({ a.x + b.x, a.y + b.y });
};

p1: Pair = { 2, 5 };
p2: Pair = { 7, 3 };
p3 = p1 + p2;
printf("pair=%d,%d\\n", p3.x, p3.y);

v: i32 = 4;
pre = ++v;
post = v++;
printf("pre=%d post=%d final=%d\\n", pre, post, v);

puts("Line1
Line2");
"""

_RTFL_CTRL_1 = """\
// Variables, logic brackets, loops, and functions
def sum = 0
def i = 1
while [i < 6] {
  sum = add(sum, i)
  inc("i")
}
def sum_str = to_string(sum)
println(concat("sum=", sum_str))

func greet {
  if [arglen = 2] {
    println(concat(arg1, arg2))
  }
  return "done"
}
println(greet("hi-", "rtfl"))
"""

_RTFL_CTRL_2 = """\
// Error blocks, local scope, and logic operators
def outer = "keep"
func test_local {
  local outer = "inner"
  println(outer)
}
test_local()
println(outer)

error err {
  def x = div(10, 0)
}
if not(equals(err, "ok")) {
  println("caught-err")
}
error ok_err {
  def y = mul(6, 7)
  println(to_string(y))
}
println(ok_err)
"""

_RTFL_CTRL_3 = """\
// Arrays, strings, and escaping rules
def arr = array
array_add(arr, "alpha")
array_add(arr, "beta")
array_set(arr, 1, "gamma")
def arr_len = array_length(arr)
println(to_string(arr_len))
println(array_get(arr, 1))

def s = "quote:\\" slash:\\\\"
println(s)
def parts = split("a:b:c", ":")
def parts_len = array_length(parts)
println(to_string(parts_len))
println(string_replace("hello-world", "world", "rtfl"))
"""

_RTFL_CTRL_4 = """\
// Undef, unfunc, eval, type checks, and boolean brackets
def flag = ![true & false]
println(to_string(flag))
println(type(123))
println(type(null))
eval("println(\\"from-eval\\")")
undef flag
print("tail:")
println("end")
"""


SPECS = {
    'roblang92005': (
        'roblang',
        'Roblang C-replacement language (#...# comments, 0x/0d/0b/float/str literals, -> functions, if/while, structs/enums/generics/pointers/operator overloading, C printf/puts) / CPython WASI',
        'https://github.com/stickyPiston/roblang',
        [
            (_ROBLANG_CTRL_1, 'Hello Ada\nWassup Bob\nsum=10\n'),
            (_ROBLANG_CTRL_2, 'Hi, John (37)!\nTesla\nenum=2\n'),
            (_ROBLANG_CTRL_3, 'x=25\n16 10 14\nbits=9 xor=1\n'),
            (_ROBLANG_CTRL_4, 'pair=9,8\npre=5 post=5 final=6\nLine1\nLine2\n'),
        ],
        [
            'printf("%d\\n", missing_var);\n',
            'x = 10 / 0;\n',
            '# unterminated comment\n',
        ],
    ),
    'rtfl92005': (
        'rtfl',
        'Rtfl procedural language (// comments, def/local/undef, [a = b]/![...] logic, if/while, func/unfunc with arg1..arglen, error blocks, \\"/\\\\ escapes, print/println) / CPython WASI',
        'https://github.com/termermc/rtfl',
        [
            (_RTFL_CTRL_1, 'sum=15\nhi-rtfl\ndone\n'),
            (_RTFL_CTRL_2, 'inner\nkeep\ncaught-err\n42\nok\n'),
            (_RTFL_CTRL_3, '2\ngamma\nquote:" slash:\\\n3\nhello-rtfl\n'),
            (_RTFL_CTRL_4, 'true\nnumber\nnull\nfrom-eval\ntail:end\n'),
        ],
        [
            'println(add(1, sub(2, 1)))\n',
            'println(missing_var)\n',
            'println("unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92005a.py', k], tests, ref)
