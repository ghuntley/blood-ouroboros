D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_dq(s, escape_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif escape_dollar and c == '$':
            out.append('\\$')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _escape_sq(s):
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
            out.append(f'\\x{o:02x}')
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
            out.append(f'\\x{o:02x}')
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
        + "'));\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print(('"
        + _escape_sq(a)
        + tag
        + _escape_sq(b)
        + "').replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_lyren(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lyren wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'let env.std.io.(println)\n\n'
        'let main := | () ->\n'
        '  println "' + _escape_dq(left, escape_dollar=True) + D + _escape_dq(right, escape_dollar=True) + '"\n'
    )
    return _make_source(raw, prog, 'lyren81055')


def emit_jou(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import "stdlib/io.jou"\n\n'
        'def main() -> int:\n'
        '    printf("%s", "' + _escape_dq(left) + D + _escape_dq(right) + '")\n'
        '    return 0\n'
    )
    return _make_source(raw, prog, 'jou81055')


def emit_kush(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'void main() {\n'
        "    print_s('" + _escape_sq(left) + D + _escape_sq(right) + "');\n"
        '}\n'
    )
    return _make_source(raw, prog, 'kush81055')


def emit_stadyn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'using System;\n'
        'class Program {\n'
        '    public static void Main() {\n'
        '        Console.Write("' + _escape_dq(left) + D + _escape_dq(right) + '");\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'stadyn81055')


def emit_rossa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rossa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'putln("' + _escape_dq(left) + D + _escape_dq(right) + '");\n'
    return _make_source(raw, prog, 'rossa81055')


def emit_lemo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lemo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT("' + _escape_dq(left) + D + _escape_dq(right) + '")\n'
    return _make_source(raw, prog, 'lemo81055')


wrap = {
    'lyren81055': emit_lyren,
    'jou81055': emit_jou,
    'kush81055': emit_kush,
    'stadyn81055': emit_stadyn,
    'rossa81055': emit_rossa,
    'lemo81055': emit_lemo,
}

# ---------------- Positive Controls ----------------

_LYREN_EFFECTS = """\
let env.core.(arith.(div), num.(u32))
let env.std.io.(println)

let rate : () -> u32 / rate

let total : u32 -> u32 / rate :=
  | net -> net + div (net * rate ()) 100

let taxed : u32 -> (() -> a / (rate, e)) -> a / e :=
  | percent -> (
    | (rate () k) -> k percent
    | x -> x
  )

let main :=
  | () ->
    let japan := with taxed 10
      total 200
    let germany := with taxed 19
      total 200
    println "Japan: ${japan}"
    println "Germany: ${germany}"
"""

_LYREN_MATCH_SLICE = """\
let env.core.(array.(array, slice), num.(u8, u16), option.(none, option, some), text.(string))
let env.std.io.(println)

let length : ref (slice u8) -> option u16 :=
  | xs when 2 <= slice.len xs -> some ((u16 xs[0] << 8) | u16 xs[1])
  | _ -> none

let told : ref (slice u8) -> string :=
  | packet -> match length packet with
    | some n -> "the frame has ${n} bytes"
    | none -> "the packet is too short"

let main :=
  | () ->
    let packet : array u8 4 := [1, 44, 7, 9]
    println (told packet[0..4])
    println (told packet[0..1])
"""

_LYREN_TASKS_COMPTIME = """\
let env.core.(effect.(log), num.(u32), task.(future, scope, spawn), text.(string))
let env.std.io.(println)

let gray : u32 -> u32 :=
  | n -> n ^ (n >> 1)

let work : string -> u32 -> u32 / log :=
  | name n ->
    println "${name} works"
    n * n

let main :=
  | () -> with scope
    let codes := comptime [gray 0, gray 1, gray 2, gray 3]
    let left := spawn (future (work "left" 3))
    let right := spawn (future (work "right" 4))
    let sum := left.await + right.await + codes[2]
    println "${sum}"
"""

_JOU_CLASS = """\
import "stdlib/io.jou"

class Greeting:
    target: byte*

    def show(self) -> None:
        printf("Hello %s\\n", self.target)

def main() -> int:
    g = Greeting{target="World"}
    g.show()
    return 0
"""

_JOU_FOR_MOD = """\
import "stdlib/io.jou"

def main() -> int:
    sum = 0
    for i = 0; i < 6; i++:
        sum += i
    printf("%d,%d\\n", sum, (-7) % 5)
    return 0
"""

_JOU_LIST_FIB = """\
import "stdlib/assert.jou"
import "stdlib/io.jou"
import "stdlib/mem.jou"

class List[T]:
    ptr: T*
    len: intnative
    capacity: intnative

    @inline
    def append(self, item: T) -> None:
        if self.capacity == self.len:
            if self.capacity == 0:
                self.capacity = 4
            else:
                self.capacity *= 2
            self.ptr = realloc(self.ptr, self.capacity * sizeof(self.ptr[0]))
            assert self.ptr != NULL
        self.ptr[self.len++] = item

def fib(n: int) -> int:
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

def main() -> int:
    numbers = List[int]{}
    numbers.append(fib(5))
    numbers.append(fib(6))
    numbers.append(fib(7))
    for i = 0; i < numbers.len; i++:
        printf("%d\\n", numbers.ptr[i])
    free(numbers.ptr)
    return 0
"""

_KUSH_SEARCH = """\
boolean equals(string s1, string s2) {
    boolean result = false;
    if s1 == s2 {
        result = true;
    } else if s1.value.size == s2.value.size {
        result = true;
        i32 i = 0;
        while i < s1.value.size {
            if (s1.value[i] != s2.value[i]) {
                result = false;
                break;
            }
            i += 1;
        }
    }
    return result;
}

i32 search(string[] array, string key) {
    i32 result = -1;
    i32 i = 0;
    while i < array.size {
        if equals(array[i], key) {
            result = i;
            break;
        }
        i += 1;
    }
    return result;
}

void main() {
    var array = ['Samuel', 'Joel', 'Akshay', 'Kush'];
    i32 idx = search(array, 'Akshay');
    print_s('idx=');
    print_i(idx);
    print_s('\\n');
}
"""

_KUSH_FACT = """\
void main() {
    var n = 5;
    var result = 1;
    var i = 1;
    while i <= n {
        result *= i;
        i += 1;
    }
    print_s('fact=');
    print_i(result);
    print_s('\\n');
}
"""

_KUSH_REC = """\
i32 gcd(i32 a, i32 b) {
    if b == 0 {
        return a;
    }
    return gcd(b, a % b);
}

void main() {
    print_i(gcd(84, 30));
    print_s('\\n');
}
"""

_STADYN_FLOW = """\
using System;
class Program {
    public static void Main() {
        var age = "42";
        Console.WriteLine("Digits: " + age.Length);
        age = Convert.ToInt32(age);
        age++;
        Console.WriteLine("Next: " + age);
    }
}
"""

_STADYN_WRAPPER = """\
using System;
class Wrapper {
    private var attribute;
    public Wrapper(var attribute) {
        this.attribute = attribute;
    }
    public var get() {
        return attribute;
    }
    public void set(var attribute) {
        this.attribute = attribute;
    }
}
class Test {
    public static var upper(var parameter) {
        return parameter.ToUpper();
    }
    public static void Main() {
        string aString;
        int aInt;
        Wrapper wrapper = new Wrapper("hello");
        aString = wrapper.get();
        Console.WriteLine(upper(aString));
        wrapper.set(9);
        aInt = wrapper.get();
        Console.WriteLine(aInt);
    }
}
"""

_STADYN_DYNAMIC_SWITCH = """\
using System;
class Program {
    public static void Main(String[] args) {
        dynamic ex;
        switch (args.Length) {
        case 0:
            ex = new ApplicationException("app");
            break;
        case 1:
            ex = new SystemException("sys");
            break;
        default:
            ex = "other";
            break;
        }
        Console.WriteLine(ex.Message);
    }
}
"""

_ROSSA_FACT = """\
fn fact(x) {
    if x > 1 then {
        return x * fact(x - 1);
    } else {
        return 1;
    }
}
putln(fact(5));
"""

_ROSSA_FIB_MAP = """\
fn fib(ref size: Number) {
    array := [0, 1] ++ alloc(size - 2);
    for i in 2 .. size do {
        array[i] = array[i - 1] + array[i - 2];
    }
    return array;
}
fib(7).map(fn(e, i) putln("{0}:{1}" & [i, e]));
"""

_ROSSA_FIZZBUZZ = """\
for i in 1 <> 6 do {
    if i % 3 == 0 && i % 5 == 0 then {
        putln("FizzBuzz");
    } elif i % 3 == 0 then {
        putln("Fizz");
    } elif i % 5 == 0 then {
        putln("Buzz");
    } else {
        putln(i);
    }
}
"""

_LEMO_LOOPS = """\
VAR result = 1
FOR i = 1 TO 6 THEN VAR result = result * i
PRINT(result)
VAR rev = 1
FOR i = 5 TO 0 STEP -1 THEN VAR rev = rev * i
PRINT(rev)
VAR w = 0
WHILE w < 4 THEN VAR w = w + 1
PRINT(w)
"""

_LEMO_LISTS = """\
VAR a = [1, 2, 3] + 4
VAR b = [10, 20] * [30, 40]
VAR c = b - -1
PRINT(a)
PRINT(c)
PRINT(b / 2)
APPEND(a, 5)
PRINT(POP(a, 0))
PRINT(EXTEND([7], [8, 9]))
"""

_LEMO_FUNCS = """\
FUN fact(n)
    IF n <= 1 THEN
        RETURN 1
    ELSE
        RETURN n * fact(n - 1)
    END
END
VAR f = FUN(x) -> x ^ 2 + 1
PRINT(fact(5))
PRINT(f(4))
PRINT(IS_FUNCTION(f))
PRINT(IS_STRING("hi"))
"""


SPECS = {
    'lyren81055': (
        'lyren',
        'Functional systems language with algebraic effects, pattern matching, guards, and println / CPython WASI',
        'https://github.com/ubugeeei-prod/lyren',
        [
            (_LYREN_EFFECTS, 'Japan: 220\nGermany: 238\n'),
            (_LYREN_MATCH_SLICE, 'the frame has 300 bytes\nthe packet is too short\n'),
            (_LYREN_TASKS_COMPTIME, 'left works\nright works\n28\n'),
            (emit_lyren('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'let env.std.io.(println)\nlet main := | () ->\n  let xs := [1]\n  println "${xs[1]}"\n',
            'let env.std.io.(println)\nlet rate : () -> u32 / rate\nlet main := | () -> println "${rate ()}"\n',
            'let x := 42\n',
        ],
    ),
    'jou81055': (
        'jou',
        'Python-syntax C-semantics language with classes, methods, C-style for loops, and printf / CPython WASI',
        'https://github.com/Akuli/jou',
        [
            (_JOU_CLASS, 'Hello World\n'),
            (_JOU_FOR_MOD, '15,3\n'),
            (_JOU_LIST_FIB, '5\n8\n13\n'),
            (emit_jou('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'import "stdlib/assert.jou"\ndef main() -> int:\n    assert 1 == 2\n    return 0\n',
            'def helper() -> int:\n    return 1\n',
            'import "stdlib/io.jou"\ndef main() -> int:\n    printf("%d", 10 / 0)\n    return 0\n',
        ],
    ),
    'kush81055': (
        'kush',
        'C/JS-inspired systems language with arrays, .value.size, while loops, and print_s / CPython WASI',
        'https://github.com/itssamuelrowe/kush',
        [
            (_KUSH_SEARCH, 'idx=2\n'),
            (_KUSH_FACT, 'fact=120\n'),
            (_KUSH_REC, '6\n'),
            (emit_kush('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'void main() {\n    print_i(missing_var);\n}\n',
            'void helper() { print_i(1); }\n',
            "void main() {\n    var arr = [1, 2];\n    print_i(arr[5]);\n}\n",
        ],
    ),
    'stadyn81055': (
        'StaDyn',
        'Hybrid static/dynamic .NET OOP language with flow-sensitive var/dynamic typing and Console.Write / CPython WASI',
        'https://github.com/ComputationalReflection/StaDyn',
        [
            (_STADYN_FLOW, 'Digits: 2\nNext: 43\n'),
            (_STADYN_WRAPPER, 'HELLO\n9\n'),
            (_STADYN_DYNAMIC_SWITCH, 'app\n'),
            (emit_stadyn('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'using System;\nclass Program { public static void Main() { var age = 10; int l = age.Length; } }\n',
            'using System;\nclass Program { public static void Main() { var x; if (1 > 0) x = "a"; else x = 5; int l = x.Length; } }\n',
            'using System;\nclass Program { public static void Main() { dynamic x = "a"; Console.WriteLine(x.Unknown); } }\n',
        ],
    ),
    'rossa81055': (
        'Rossa',
        'Multi-paradigm scripting language with fn, .. / <> ranges, .map, & format, and putln / CPython WASI',
        'https://github.com/Nallantli/Rossa',
        [
            (_ROSSA_FACT, '120\n'),
            (_ROSSA_FIB_MAP, '0:0\n1:1\n2:1\n3:2\n4:3\n5:5\n6:8\n'),
            (_ROSSA_FIZZBUZZ, '1\n2\nFizz\n4\nBuzz\nFizz\n'),
            (emit_rossa('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'putln(1 / 0);\n',
            'putln(undefined_symbol);\n',
            'if true then { putln(1);\n',
        ],
    ),
    'lemo81055': (
        'TypeScript-Programming.Language',
        'Lemo BASIC-inspired language with EBNF grammar, FOR/TO/STEP, FUN, list + - * / ops, and PRINT / CPython WASI',
        'https://github.com/amoshnin/TypeScript-Programming.Language',
        [
            (_LEMO_LOOPS, '120\n120\n4\n'),
            (_LEMO_LISTS, '[1, 2, 3, 4]\n[10, 20, 30]\n30\n1\n[7, 8, 9]\n'),
            (_LEMO_FUNCS, '120\n17\n1\n1\n'),
            (emit_lemo('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'FUN test(a) -> a / 0\nPRINT(test(12345))\n',
            '200 200 +\n',
            'PRINT([1, 2] / 5)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81055a.py', k], tests, ref)
