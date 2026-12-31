"""Builder module for Wave 820 Lane 38 (exp82038a): Pulzar, wyve, Penguin, expyssion."""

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


def emit_pulzar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'Program Console;\n'
        'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    )
    return _make_source(raw, prog, 'pulzar82038')


def emit_wyve(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Wyve Log() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'int main(void) {\n'
        '    Log(@"%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'wyve82038')


def emit_penguin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'null main() {\n'
        '    write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'penguin82038')


def emit_expyssion(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('expyssion print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'expyssion82038')


wrap = {
    'pulzar82038': emit_pulzar,
    'wyve82038': emit_wyve,
    'penguin82038': emit_penguin,
    'expyssion82038': emit_expyssion,
}


_PULZAR_1 = """\
Program Console;
include math;
|** factorial + for-loop + if/mod **|
int n = 5!;
echo n;
var i = 0;
for i :: i < 4 :: ++i {
    if i mod 2 == 0 {
        print i;
    } else {
        print "*";
    }
}
echo "";
"""

_PULZAR_2 = """\
include math;
func circle_int : r {
    return floor(pi * r ** 2);
}
func greet : who {
    echo "Hello" + "\\s" + who + "!";
}
greet : "Pulzar";
echo circle_int : 3;
"""

_PULZAR_3 = """\
var arr = [10, 20, 30, 40];
var acc = 0;
var k = 0;
while k < len(arr) {
    if arr[k] < 20 {
        acc = acc + 1;
    } else if arr[k] == 20 {
        acc = acc + 20;
    } else {
        acc = acc + arr[k];
    }
    ++k;
}
echo acc;
"""

_WYVE_1 = """\
@interface Mix
@effect(reads(input, output), writes(output))
@bounds(input: n, output: n)
@vectorize(require, width: 8)
+ (void)add:(const float *restrict)input
   scaledBy:(float)gain
         to:(float *restrict)output
      count:(UInteger)n;
@end

@implementation Mix
+ (void)add:(const float *restrict)input
   scaledBy:(float)gain
         to:(float *restrict)output
      count:(UInteger)n
{
    for (UInteger i = 0; i < n; i++) {
        output[i] = gain * input[i] + output[i];
    }
}
@end

int main(void)
{
    float voice[4];
    float master[4];
    for (UInteger i = 0; i < 4; i++) { voice[i] = 1.0f; }
    [Mix add:voice scaledBy:0.5f to:master count:4];
    Log(@"master[3] = %.2f", master[3]);
    return 0;
}
"""

_WYVE_2 = """\
int fib(int n) {
    if (n <= 1) { return n; }
    return fib(n - 1) + fib(n - 2);
}
int main(void) {
    int k = 0;
    int s = 0;
    while (k < 7) {
        s += fib(k);
        k++;
    }
    Log(@"fib7=%d sum=%d", fib(7), s);
    return 0;
}
"""

_WYVE_3 = """\
@interface Vec
@effect(reads(a), writes(b))
@bounds(a: n, b: n)
+ (void)copyOdd:(const int *restrict)a into:(int *restrict)b count:(UInteger)n;
@end
@implementation Vec
+ (void)copyOdd:(const int *restrict)a into:(int *restrict)b count:(UInteger)n {
    for (UInteger i = 0; i < n; i++) {
        if (a[i] % 2 != 0) { b[i] = a[i] * 2; }
        else { b[i] = a[i]; }
    }
}
@end
int main(void) {
    int src[4] = {1, 2, 3, 4};
    int dst[4];
    [Vec copyOdd:src into:dst count:4];
    Log(@"%d,%d,%d,%d", dst[0], dst[1], dst[2], dst[3]);
    return 0;
}
"""

_WYVE_BAD_ALIAS = """\
@interface Mix
@effect(reads(input, output), writes(output))
@bounds(input: n, output: n)
+ (void)add:(const float *restrict)input
         to:(float *restrict)output
      count:(UInteger)n;
@end
@implementation Mix
+ (void)add:(const float *restrict)input
         to:(float *restrict)output
      count:(UInteger)n {
    for (UInteger i = 0; i < n; i++) { output[i] = input[i] + output[i]; }
}
@end
int main(void) {
    float voice[4];
    [Mix add:voice to:voice count:4];
    return 0;
}
"""

_PENGUIN_1 = """\
/* Forward call test */
null main() {
    write(isEven(10), ":", isEven(7));
}
bool isEven(int a) { return a % 2 == 0; }
"""

_PENGUIN_2 = """\
null main() {
    int a = 5;
    if (a > 2) {
        string a = "str";
        write(a, ",");
    } else {
        bool a = true;
        write(a, ",");
    }
    write(a + 2);
}
"""

_PENGUIN_3 = """\
null main() {
    int sum = 0;
    for (int i = 0; i < 8; ++i) {
        if (i == 2) { continue; }
        if (i == 6) { break; }
        sum = sum + i;
    }
    double d = .5e2;
    bool x = (true xor false) and (false or true);
    write(sum, "|", 2 ** 4, "|", d, "|", x);
}
"""

_EXPY_1 = """\
febonacci= n: if n<= 1 (: n) (: (febonacci n- 1)+ febonacci n- 2)
print (febonacci 10)
"""

_EXPY_2 = """\
nums= :
  for (range 15) x:
    yield x
res= list (for nums x:
  if x%3== 0 (: yield x* x)
)
print res
"""

_EXPY_3 = """\
find_first= limit:
  i= 0
  while (: i< limit) :
    if i*i> 20 (: return i)
    i= i+ 1
  return -1
msg= try (: raise "boom") (e: e)
print (find_first 10) msg
"""


SPECS = {
    'pulzar82038': (
        'Pulzar',
        'Experimental static/dynamic language (Program/include/|**...**/|int/var/echo/print/if/for ::/while/func :/arrays/math) / CPython WASI',
        'https://github.com/pulzarlang/Pulzar',
        [
            (_PULZAR_1, '120\n0*2*\n'),
            (_PULZAR_2, 'Hello Pulzar!\n28\n'),
            (_PULZAR_3, '91\n'),
        ],
        [
            'int n = "wrong";\n',
            '|** unclosed comment\n',
            'echo 10 / 0;\n',
            'echo unknown_var;\n',
        ],
    ),
    'wyve82038': (
        'wyve',
        'Objective-C-syntax contract language (@interface/@implementation/@effect/@bounds/@vectorize/for/while/if/Log) / CPython WASI',
        'https://github.com/wyve-lang/wyve',
        [
            (_WYVE_1, 'master[3] = 0.50\n'),
            (_WYVE_2, 'fib7=13 sum=20\n'),
            (_WYVE_3, '2,2,6,4\n'),
        ],
        [
            _WYVE_BAD_ALIAS,
            'int main(void) { int a[2]; Log(@"%d", a[5]); return 0; }\n',
            'int main(void) { int x = 10 / 0; return x; }\n',
            'int helper(void) { return 1; }\n',
        ],
    ),
    'penguin82038': (
        'Penguin',
        'C++-like imperative language (int/double/string/bool/null/and/or/xor/**/++/-/for/while/break/continue/local scopes/write) / CPython WASI',
        'https://github.com/exsandebest/Penguin',
        [
            (_PENGUIN_1, 'true:false'),
            (_PENGUIN_2, 'str,7'),
            (_PENGUIN_3, '13|16|50.0|true'),
        ],
        [
            'null helper() { write(1); }\n',
            'null main() { int a = "bad"; }\n',
            'null main() { break; }\n',
            'null main() { /* unclosed }\n',
        ],
    ),
    'expyssion82038': (
        'expyssion',
        'Python-hosted expression language (=/:/if/while/for/try/yield/return/break/continue/list/range/print) / CPython WASI',
        'https://github.com/ZisIsNotZis/expyssion',
        [
            (_EXPY_1, '55\n'),
            (_EXPY_2, '[0, 9, 36, 81, 144]\n'),
            (_EXPY_3, '5 boom\n'),
        ],
        [
            'yield 1\n',
            'return 42\n',
            'if True break\n',
            'print unknown_x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82038a.py', k], tests, ref)
