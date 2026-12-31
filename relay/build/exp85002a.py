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


def emit_wacc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'begin\n  print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nend\n'
    return _make_source(raw, prog, 'wacc85002')


def emit_replang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('REPLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'replang85002')


def emit_hexen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern fn printf(u8* fmt, ...) i32\n'
        'fn main() i32 {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'hexen85002')


def emit_qblang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('qb-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'qblang85002')


def emit_brine(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    depth = 0
    for ch in left + right:
        if ch == '[':
            depth += 1
        elif ch == ']':
            depth -= 1
            if depth < 0:
                raise ValueError('Brine wrapper requires balanced brackets')
    if depth != 0:
        raise ValueError('Brine wrapper requires balanced brackets')
    prog = '[' + left + D + right + '].'
    return _make_source(raw, prog, 'brine85002')


wrap = {
    'wacc85002': emit_wacc,
    'replang85002': emit_replang,
    'hexen85002': emit_hexen,
    'qblang85002': emit_qblang,
    'brine85002': emit_brine,
}


# --- Positive controls & negative checks ---

_WACC_CTRL_1 = """\
begin
  int f(int x) is
    int z = 0;
    while x > z do
      z = z + 1
    done;
    return z
  end

  int s = call f(8);
  println s
end
"""

_WACC_CTRL_2 = """\
begin
  int[] xs = [3, 6, 9, 12];
  int i = 0;
  int sum = 0;
  while i < len xs do
    sum = sum + xs[i];
    i = i + 1
  done;
  print "len=";
  print len xs;
  print ",sum=";
  println sum
end
"""

_WACC_CTRL_3 = """\
begin
  pair(int, char) p = newpair(65, 'Z');
  int a = fst p;
  char b = snd p;
  if a == 65 && b == 'Z' then
    print chr a;
    print ":";
    println ord b
  else
    println "bad"
  fi
end
"""

_WACC_CTRL_4 = """\
begin
  int fact(int n) is
    if n <= 1 then
      return 1
    else
      int prev = call fact(n - 1);
      return n * prev
    fi
  end

  int r = call fact(6);
  println r;
  exit 0
end
"""

_REPLANG_CTRL_1 = """\
int x = 3;
bool y = True;
print "hello " * 2;
print (x + 2) * 3 > 10;
print -2^4 == -(2^4)
"""

_REPLANG_CTRL_2 = """\
def add int x int y -> int = x + y;
def factorial int n -> int = if n < 2 then 1 else n * factorial(n - 1);
print add(3, 4.5);
print factorial(5);
print add(factorial(3), -2)
"""

_REPLANG_CTRL_3 = """\
int x = 0;
int whileValue = while x < 4 do print x = x + 1 end;
print whileValue;
print (tostr 4) + "you"
"""

_REPLANG_CTRL_4 = """\
int x = 3;
{ x = 5; print x; int y = x + 10; print y };
print x;
print tobool 0
"""

_HEXEN_CTRL_1 = """\
extern fn printf(u8* fmt, ...) i32

enum Option[T] { T Some  None }

fn find_first_even(i32[5] xs) Option[i32] {
    for u32 i = 0 to 5 {
        if xs[i] % 2 == 0 { return .Some{xs[i]} }
    }
    return .None
}

fn main() i32 {
    i32[5] nums = {1, 3, 8, 5, 2}
    match find_first_even(nums) {
        .Some{v} { printf("found: %d\\n", v) }
        .None    { printf("none\\n") }
    }
    return 0
}
"""

_HEXEN_CTRL_2 = """\
extern fn printf(u8* fmt, ...) i32

struct M[T, u32 R, u32 C] { T[R * C] e }

fn matmul[T, u32 R, u32 K, u32 Cc](M[T, R, K] a, M[T, K, Cc] b) M[T, R, Cc] {
    M[T, R, Cc] out
    for u32 i = 0 to R {
        for u32 j = 0 to Cc {
            T sum = (T)0
            for u32 k = 0 to K { sum = sum + a.e[i * K + k] * b.e[k * Cc + j] }
            out.e[i * Cc + j] = sum
        }
    }
    return out
}

fn main() i32 {
    M[i32, 2, 2] a = { .e = {1, 2, 3, 4} }
    M[i32, 2, 2] b = { .e = {5, 6, 7, 8} }
    M[i32, 2, 2] c = matmul(a, b)
    printf("%d,%d,%d,%d\\n", c.e[0], c.e[1], c.e[2], c.e[3])
    return 0
}
"""

_HEXEN_CTRL_3 = """\
extern fn printf(u8* fmt, ...) i32

struct Circle { i32 r }
impl Circle { fn area() i32 { return 42 } }
fn t_area[T](void* p) i32 { T* o = (T*)p  return o.area() }
struct DynA[fn(void*) i32 F] { void* obj }
impl DynA[F] { fn area() i32 { return F(self.obj) } }

fn main() i32 {
    Circle c = { .r = 1 }
    DynA[t_area[Circle]] d = { .obj = (void*)&c }
    printf("area=%d,sz=%d\\n", d.area(), (i32)sizeof(d))
    return 0
}
"""

_HEXEN_CTRL_4 = """\
extern fn printf(u8* fmt, ...) i32

struct Base { i32 id }
struct Derived { super Base b  i32 extra }

fn main() i32 {
    Derived d = { .b = { .id = 7 }, .extra = 9 }
    i32 acc = 0
    while acc < 10 {
        acc = acc + d.id
    }
    printf("%d:%d\\n", acc, d.extra)
    return 0
}
"""

_QBLANG_CTRL_1 = """\
let n = 3;
while (n > 0) {
    print n;
    n = n - 1;
}
"""

_QBLANG_CTRL_2 = """\
fun fact(n) {
    if (n == 0) return 1;
    return n * fact(n - 1);
}
print fact(5);
"""

_QBLANG_CTRL_3 = """\
fun outer() {
    let x = 42;
    fun inner() {
        return x;
    }
    return inner;
}
let f = outer();
print f();
"""

_QBLANG_CTRL_4 = """\
let a = [1, 2];
let b = a;
b[0] = 99;
print a;
print a[0];
"""

_BRINE_CTRL_1 = """\
[Hello world!].
"""

_BRINE_CTRL_2 = """\
%[ab]{}<[cd]|^>|^.
"""

_BRINE_CTRL_3 = """\
%<[11111]^>[^<<<.]^<
%<%>[11]^<%<[1]^^^>
[^<<<|^^[]<|^>|^=^>~]~
"""

_BRINE_CTRL_4 = """\
%[hi]?<[.]^>[^<.!.]~
"""


SPECS = {
    'wacc85002': (
        'WACC',
        'WACC statically-typed imperative teaching language (begin-end/int-bool-char-string-pair-arrays/if-fi/while-done/call/print/len-ord-chr) / CPython WASI',
        'https://github.com/cottand/WACC',
        [
            (_WACC_CTRL_1, '8\n'),
            (_WACC_CTRL_2, 'len=4,sum=30\n'),
            (_WACC_CTRL_3, 'A:90\n'),
            (_WACC_CTRL_4, '720\n'),
        ],
        [
            'begin int x = "bad" end\n',
            'begin if 1 then println "no" else println "no" fi end\n',
            'begin println missing_var end\n',
        ],
    ),
    'replang85002': (
        'REPLang',
        'REPLang statically-typed expression language (int-float-str-bool/var decl-assign/blocks/if-then-else/while-do-end/def-call/conversions/print) / CPython WASI',
        'https://github.com/klasocki/REPLang',
        [
            (_REPLANG_CTRL_1, 'hello hello \nTrue\nFalse\n'),
            (_REPLANG_CTRL_2, '7\n120\n4\n'),
            (_REPLANG_CTRL_3, '1\n2\n3\n4\n4\n4you\n'),
            (_REPLANG_CTRL_4, '5\n15\n3\nFalse\n'),
        ],
        [
            'int x = "not_an_int"\n',
            'if 1 then 2 else 3\n',
            'def f int n -> int = n; f("hello")\n',
        ],
    ),
    'hexen85002': (
        'hexen',
        'Hexen statically-typed systems language (type-first decls/structs/enums/const-generics/impl/match/for-to/while/extern fn printf) / CPython WASI',
        'https://github.com/ecleticchocolate/hexen',
        [
            (_HEXEN_CTRL_1, 'found: 8\n'),
            (_HEXEN_CTRL_2, '19,22,43,50\n'),
            (_HEXEN_CTRL_3, 'area=42,sz=8\n'),
            (_HEXEN_CTRL_4, '14:9\n'),
        ],
        [
            'extern fn printf(u8* fmt, ...) i32\nstruct M[T, u32 R, u32 C] { T[R * C] e }\nfn mul[T, u32 R, u32 K, u32 Cc](M[T, R, K] a, M[T, K, Cc] b) i32 { return 0 }\nfn main() i32 { M[i32, 2, 3] a  M[i32, 4, 2] b  return mul(a, b) }\n',
            'fn main() i32 { return unknown_var }\n',
            'fn main() i32 { return 1 }\n',
        ],
    ),
    'qblang85002': (
        'qb-lang',
        'qb-lang dynamically-typed lexically-scoped language (let/if-else/while/fun-return/closures/reference arrays/static resolver/print) / CPython WASI',
        'https://github.com/shloka2598/qb-lang',
        [
            (_QBLANG_CTRL_1, '3\n2\n1\n'),
            (_QBLANG_CTRL_2, '120\n'),
            (_QBLANG_CTRL_3, '42\n'),
            (_QBLANG_CTRL_4, '[99, 2]\n99\n'),
        ],
        [
            'return 42;\n',
            'print undefined_var;\n',
            '{ let a = a; }\n',
        ],
    ),
    'brine85002': (
        'brine',
        'brine binary tree-based esoteric language ($ % [] ^ < > | { } ? ! = ~ , .) with nested string nodes / CPython WASI',
        'https://github.com/defseg/brine',
        [
            (_BRINE_CTRL_1, 'Hello world!'),
            (_BRINE_CTRL_2, 'abcdab'),
            (_BRINE_CTRL_3, '111'),
            (_BRINE_CTRL_4, '.hi'),
        ],
        [
            '[unterminated\n',
            'extra_close]\n',
            '<.\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85002a.py', k], tests, ref)
