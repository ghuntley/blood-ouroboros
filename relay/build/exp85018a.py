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


def emit_ceci(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ceci wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'ceci85018')


def emit_one(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(program W (main args (print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")))\n'
    return _make_source(raw, prog, 'one85018')


def emit_dillrex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('dillrex-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'dillrex85018')


def emit_whynot(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('whynotlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Writeln("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'whynot85018')


def emit_lagger(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lagger wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'int main() { println("' + _escape_c_double(left) + D + _escape_c_double(right) + '"); return 0; }\n'
    return _make_source(raw, prog, 'lagger85018')


wrap = {
    'ceci85018': emit_ceci,
    'one85018': emit_one,
    'dillrex85018': emit_dillrex,
    'whynot85018': emit_whynot,
    'lagger85018': emit_lagger,
}


# --- Positive controls ---

_CECI_CTRL_1 = """\
function addOne() {
  return pipe + 1;
}
function double() {
  return pipe * 2;
}
print 5 into addOne();
print 2 into double() into double() into double() into double();
print 1 - (1 + 1) * (2 ^ 2);
"""

_CECI_CTRL_2 = """\
function printAndAdd() {
  print pipe;
  return pipe + 1;
}
loop(let i = 0; i < 3; i = i into printAndAdd();) {
  pass;
}
"""

_CECI_CTRL_3 = """\
function whichNumberIsGreater(a, b) {
  if (a > b) {
    print a;
  } elif (b > a) {
    print b;
  } else {
    print "They're equal.";
  }
}
whichNumberIsGreater(2, 1);
whichNumberIsGreater(2, 3);
whichNumberIsGreater(2, 2);
"""

_CECI_CTRL_4 = """\
function fibIter(n) {
  let a = 0;
  let b = 1;
  let next = 0;
  loop(let i = 1; i < n; i = i + 1;) {
    next = a + b;
    a = b;
    b = next;
  }
  return b;
}
function fibRec(n) {
  if (n <= 1) {
    return n;
  }
  return fibRec(n - 1) + fibRec(n - 2);
}
print fibIter(10);
print fibRec(10);
"""

_ONE_CTRL_1 = """\
// Program, main, variables, constants, and math
(program Demo
  ((int) global-var g 10)
  (main args
    ((int) var x 123)
    ((int) let c 321)
    (println (+ ($ x) (@ c) ($ g)))
    (println (* (- 10 3) (/ 18 3)))
    (println (sqrt 64))
    (println (abs -42))
  )
)
"""

_ONE_CTRL_2 = """\
// String operations and print without newline
(program StrOps
  (main args
    ((str) let raw "  hello,one  ")
    ((str) var clean (trim (@ raw)))
    (print (substr ($ clean) 0 5))
    (print ":")
    (println (strlen ($ clean)))
    (println (concat "n=" (to-str (to-int "77")) " b=" (to-str (to-bool 1))))
  )
)
"""

_ONE_CTRL_3 = """\
// Boolean comparisons and conditionals
(program LogicCheck
  (main args
    ((int) var a 15)
    ((int) let b 20)
    (println (== 1 1))
    (println (= "abc" "abc"))
    (if (< ($ a) (@ b))
      (println (concat "lt:" (to-str (>= (@ b) ($ a)))))
      (println "ge")
    )
  )
)
"""

_ONE_CTRL_4 = """\
// Variable mutation, global-let, double conversion, and split
(program MutateAndSplit
  ((str) global-let sep ",")
  (main args
    ((int) var acc 5)
    (set acc (+ ($ acc) 17))
    ((double) var d (to-double ($ acc)))
    (println (concat "acc=" (to-str ($ acc)) "|d=" (to-str ($ d))))
    (println (split "alpha,beta,gamma" (@ sep)))
  )
)
"""

_DILLREX_CTRL_1 = """\
# Basic function, loop, and string concatenation
fn main then
    print("Hello from Dillrex")
    set x = 0
    loop x < 3 then
        print("x = " + x)
        set x = x + 1
    end
end
main()
"""

_DILLREX_CTRL_2 = """\
# Lists, indexing, push/pop, and string helpers
set names = ["Dylan", "Max"]
push(names, "Sam")
set names[1] = upper("rex")
print(names[0] + ":" + names[1] + ":" + names[2])
set popped = pop(names)
print("popped=" + popped + ",len=" + len(names) + ",has=" + contains(names, "Dylan"))
"""

_DILLREX_CTRL_3 = """\
# Recursion, elif/else, and math built-ins
fn fact(n) then
    if n <= 1 then
        return 1
    end
    return n * fact(n - 1)
end

set v = fact(6)
if v < 500 then
    print("low")
elif v == 720 then
    print("exact:" + v + ":" + abs(-9) + ":" + max(3, 8, 5))
else
    print("high")
end
"""

_DILLREX_CTRL_4 = """\
# try / catch / throw and type conversions
fn risky(flag) then
    if flag then
        throw "custom problem"
    end
    return "ok"
end

try then
    print(risky(true))
catch err then
    print("caught " + err + " " + kind(42) + " " + num("19"))
end
"""

_WHYNOT_CTRL_1 = """\
// QuickSort with array passed by reference
func QuickSort(array, first, last)
begin
    if (last <= first)
        return 0

    var pivotIndex := Partition(array, first, last)
    QuickSort(array, first, pivotIndex - 1)
    QuickSort(array, pivotIndex + 1, last)
end

func Partition(array, first, last)
begin
    var pivotIndex := first
    var pivot := array[first]
    var i := first + 1
    while (i <= last)
    begin
        if (array[i] < pivot)
        begin
            pivotIndex := pivotIndex + 1
            Swap(array, pivotIndex, i)
        end
        i := i + 1
    end
    Swap(array, pivotIndex, first)
    return pivotIndex
end

var arr := [5, 1, 4, 2, 8]
QuickSort(arr, 0, 4)
Writeln(ToString(arr[0]) + "," + ToString(arr[1]) + "," + ToString(arr[2]) + "," + ToString(arr[3]) + "," + ToString(arr[4]))
"""

_WHYNOT_CTRL_2 = """\
// Recursive Fibonacci and ToNumber/ToString
func Fib(n)
begin
    if (n <= 1)
        return n
    return Fib(n - 1) + Fib(n - 2)
end

var k := ToNumber("9")
Writeln("fib(" + ToString(k) + ")=" + ToString(Fib(k)))
"""

_WHYNOT_CTRL_3 = """\
// Block scoping and 0/1 boolean expressions
var x := 100
begin
    var x := 25
    if ((x < 50) && (x != 0))
    begin
        Writeln("inner:" + ToString(x))
    end
end
Writeln("outer:" + ToString(x))
"""

_WHYNOT_CTRL_4 = """\
// Factorial loop with if/else
func Fact(n)
begin
    var res := 1
    var i := 2
    while (i <= n)
    begin
        res := res * i
        i := i + 1
    end
    return res
end

var f := Fact(6)
if (f == 720)
    Writeln("fact6=720")
else
    Writeln("bad")
"""

_LAGGER_CTRL_1 = """\
int questionOfLife() {
    return 42;
}

string hello() {
    return "Bonjour! :)";
}

boolean isEven(int number) {
    return number % 2 == 0;
}

int main() {
    println(questionOfLife());
    println(hello());
    println(isEven(42));
    return 0;
}
"""

_LAGGER_CTRL_2 = """\
int sumOdd(int limit) {
    int i = 0;
    int total = 0;
    while (i < limit) {
        i = i + 1;
        if (i % 2 == 0) {
            continue;
        }
        if (i > 9) {
            break;
        }
        total = total + i;
    }
    return total;
}

int main() {
    println(sumOdd(20));
    return 0;
}
"""

_LAGGER_CTRL_3 = """\
int bump(int& target, int delta) {
    target = target + delta;
    return target;
}

int main() {
    int count = 10;
    int after = bump(count, 15);
    println(count);
    println(after);
    return 0;
}
"""

_LAGGER_CTRL_4 = """\
int score(int x) {
    return x + 1;
}

int score(int x) {
    return x * 3;
}

int main() {
    int v = 7;
    {
        string v = "shadowed";
        println(v);
    }
    println(score(v));
    return 0;
}
"""


SPECS = {
    'ceci85018': (
        'ceci',
        'Ceci imperative/piping language (let, function/return, into/pipe chaining, if/elif/else, loop while/for, print, ^) / CPython WASI',
        'https://github.com/xcjackpan/ceci',
        [
            (_CECI_CTRL_1, '6\n32\n-7\n'),
            (_CECI_CTRL_2, '0\n1\n2\n'),
            (_CECI_CTRL_3, "2\n3\nThey're equal.\n"),
            (_CECI_CTRL_4, '55\n55\n'),
        ],
        [
            'print pipe;\n',
            'let x = 1 / 0;\n',
            'if (1 < 2) { print 1;\n',
        ],
    ),
    'one85018': (
        'One',
        'One S-expression language (program/main, var/let/global-var/global-let, $/@, types/casts, math, strings, print/println) / CPython WASI',
        'https://github.com/PenguRengu/One',
        [
            (_ONE_CTRL_1, '454\n42\n8\n42\n'),
            (_ONE_CTRL_2, 'hello:9\nn=77 b=true\n'),
            (_ONE_CTRL_3, 'true\ntrue\nlt:true\n'),
            (_ONE_CTRL_4, 'acc=22|d=22\n[alpha, beta, gamma]\n'),
        ],
        [
            '(program Bad (main args (println ($ missing))))\n',
            '(program Bad (main args ((int) let k 5) (set k 9)))\n',
            '(program Bad (main args (println (+ 1 2))\n',
        ],
    ),
    'dillrex85018': (
        'dillrex-lang',
        'Dillrex dynamically-typed scripting language (set, fn/return, if/elif/else/end, loop/end, try/catch/throw, lists, print) / CPython WASI',
        'https://github.com/Dillrex/dillrex-lang',
        [
            (_DILLREX_CTRL_1, 'Hello from Dillrex\nx = 0\nx = 1\nx = 2\n'),
            (_DILLREX_CTRL_2, 'Dylan:REX:Sam\npopped=Sam,len=2,has=true\n'),
            (_DILLREX_CTRL_3, 'exact:720:9:8\n'),
            (_DILLREX_CTRL_4, 'caught custom problem num 19\n'),
        ],
        [
            'throw "uncaught"\n',
            'print(undefined_var)\n',
            'if true then print(1)\n',
        ],
    ),
    'whynot85018': (
        'whynotlang',
        'WhyNotLang imperative language (func/begin/end, var/:=, block/global scope, if/else, while, arrays by ref, Writeln) / CPython WASI',
        'https://github.com/pkedziora/whynotlang',
        [
            (_WHYNOT_CTRL_1, '1,2,4,5,8\n'),
            (_WHYNOT_CTRL_2, 'fib(9)=34\n'),
            (_WHYNOT_CTRL_3, 'inner:25\nouter:100\n'),
            (_WHYNOT_CTRL_4, 'fact6=720\n'),
        ],
        [
            'Writeln(missingVar)\n',
            'var x := 10 / 0\n',
            'func Bad() begin Writeln("unclosed")\n',
        ],
    ),
    'lagger85018': (
        'lagger',
        'Lagger statically type-checked imperative language (int/boolean/string, value/ref params, shadowing, while/break/continue, println) / CPython WASI',
        'https://github.com/PBundyra/lagger',
        [
            (_LAGGER_CTRL_1, '42\nBonjour! :)\ntrue\n'),
            (_LAGGER_CTRL_2, '25\n'),
            (_LAGGER_CTRL_3, '25\n25\n'),
            (_LAGGER_CTRL_4, 'shadowed\n21\n'),
        ],
        [
            'int main() { int x = "wrong"; return 0; }\n',
            'int main() { if (42) { println("bad"); } return 0; }\n',
            'int main() { error("boom"); return 0; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85018a.py', k], tests, ref)
