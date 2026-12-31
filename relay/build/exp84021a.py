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


def _balanced_parens(s):
    d = 0
    for c in s:
        if c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d < 0:
                return False
    return d == 0


def emit_pingul(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pingul wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'pingul84021')


def emit_f0(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'val main =\n  print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n  0\n'
    return _make_source(raw, prog, 'f084021')


def emit_dr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DRCompiler wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'plan MORNING_COFFEE()\n{\n    SHOW "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n}\n'
    return _make_source(raw, prog, 'drlang84021')


def emit_blobble(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('blobble wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    if not _balanced_parens(left) or not _balanced_parens(right):
        raise ValueError('blobble @(...) wrapper requires balanced parentheses')
    prog = 'log(@(' + left + D + right + '))\n'
    return _make_source(raw, prog, 'blobble84021')


wrap = {
    'pingul84021': emit_pingul,
    'f084021': emit_f0,
    'drlang84021': emit_dr,
    'blobble84021': emit_blobble,
}


# ---- PinguL Controls ----
_PINGUL_CTRL_1 = """\
var fib = func(n) {
  return if (n <= 1) {
    n
  } else {
    fib(n - 1) + fib(n - 2);
  }
};
print(fib(10));
print(fib(7));
"""

_PINGUL_CTRL_2 = """\
var map = func(list, fun) {
  var iter = func(list, acc) {
    if (len(list) == 0) {
      return acc;
    }
    return iter(tail(list), append(acc, fun(head(list))));
  };
  return iter(list, []);
};

var reduce = func(list, fun, initial) {
  var iter = func(list, acc) {
    if (len(list) == 0) {
      return acc;
    }
    return iter(tail(list), fun(acc, head(list)));
  };
  return iter(list, initial);
};

var nums = [1, 2, 3, 4, 5];
var sum = func(x, y) { return x + y; };
var square = func(x) { return x * x; };
print("SQUARES: ");
print(map(nums, square));
print("SUM: ");
print(reduce(nums, sum, 0));
"""

_PINGUL_CTRL_3 = """\
var name = "James";
var surname = "Bond";
var greeting = surname + ". " + name + " " + surname + "!";
print(greeting);
print(len(greeting));
print(5 + true);
print(10 * false);
print(10 + not false);
print(3 == true);
print(-4 / 2);
print(10 / 3);
"""

_PINGUL_CTRL_4 = """\
var make_adder = func(base) {
  return func(x) {
    if (x == 0) {
      return base;
    } else {
      return base + x;
    }
  };
};
var add7 = make_adder(7);
var xs = prepend([20, 30], 10);
print(add7(head(xs)));
print(pop(xs));
if (3) {
  print("truthy");
} else {
  print("falsy");
}
"""


# ---- F0 Controls ----
_F0_CTRL_1 = """\
fun fib a b i stop =
  if i == stop then ()
  else print "fib(";
       printint i;
       print ") = ";
       printint (a + b);
       print "\\n";
       fib b (a + b) (i + 1) stop

val main =
  fib 0 1 2 7 ;
  0
"""

_F0_CTRL_2 = """\
datatype 'a list = Empty of () | Cons of 'a * 'a list

fun sum l =
  case l of
    Empty () => 0
  | Cons (x, xs) => x + sum xs

fun tabulate f n =
  if n == 0
    then Empty ()
    else Cons (f n, tabulate f (n - 1))

val main =
  printint (sum (tabulate id 10));
  println "";
  0
"""

_F0_CTRL_3 = """\
(*@requires 0 <= n && n < 17 @*)
(*@ensures result > 0 @*)
fun fact n =
  if n == 0
    then 1
    else n * fact (n - 1)

datatype ('a, 'b) either = Left of 'a | Right of 'b

fun bind x f =
  case x of
    Left e => Left e
  | Right v => f v

fun return v = Right v

fun validate_int x =
  if x <= 0
    then Left "Numbers must be positive"
    else print "Validated ";
         printint x;
         print "\\n";
         Right x

fun try_add x y =
  bind (validate_int x) $ fn a =>
  bind (validate_int y) $ fn b =>
  return $ string_fromint $ a + b

val main =
  printint $ fact 6;
  print "\\n";
  case try_add (4) (-3) of
    Left e => println e ; 0
  | Right a => print a ; println "" ; 0
"""

_F0_CTRL_4 = """\
val main =
  let
    val base = 100
    fun bump x = x + base
    val pair = (bump 12, string_join ("F0", "-ML"))
  in
    case pair of
      (n, s) =>
        print s;
        print ":";
        printint n;
        print ":";
        printint (string_length s);
        println ""
  end ;
  0
"""


# ---- DRCompiler Controls ----
_DR_CTRL_1 = """\
#ATTACH files

plan MORNING_COFFEE()
{
    // NOTE: Define program task boundaries
    file task_count = 5;
    duration execution_time = 10.5;
    note message = "Processing routine tasks";
    status completed = false;

    CHECK (task_count >= 5)
    {
        SHOW message;
        SHOW execution_time;
        completed = true;
    }
    REJECT
    {
        SHOW "Task count is too low";
    }
    SHOW completed;
}
"""

_DR_CTRL_2 = """\
plan file factorial(file n)
{
    CHECK (n <= 1)
    {
        SUBMIT 1;
    }
    SUBMIT n * factorial(n - 1);
}

plan MORNING_COFFEE()
{
    file total = 0;
    CHECKLIST (file i = 1; i <= 5; i++)
    {
        total = total + i;
    }
    SHOW total;
    SHOW factorial(6);
}
"""

_DR_CTRL_3 = """\
OFFICE Routine
{
    plan status is_even(file x)
    {
        SUBMIT (x % 2) == 0;
    }

    plan MORNING_COFFEE()
    {
        file n = 4;
        file acc = 1;
        REWORK (n > 0)
        {
            acc = acc * 2;
            --n;
        }
        SHOW acc;
        SHOW is_even(acc);
    }
}
"""

_DR_CTRL_4 = """\
plan MORNING_COFFEE()
{
    file x = 10;
    {
        file x = 25;
        SHOW x;
    }
    SHOW x;
    note tag = "DR-" + "ok";
    SHOW tag;
}
"""


# ---- Blobble Controls ----
_BLOBBLE_CTRL_1 = """\
# Define a string blob
(greeting|@(Hello, Blobble!))
(logGreeting|log(@(My greeting is :greeting!)))

# Define an integer blob
(integer|^42)
(addTen|add(^10))
(added|addTen(integer))
(logAdded|log(added))

logGreeting()
if(integer>^50 logAdded())
if(integer<^50 logAdded())
"""

_BLOBBLE_CTRL_2 = """\
# Recursive Fibonacci Function
(fib|
    (n|intOf())
    if(n=^0) ^0
    if(n=^1) ^1
    fib(n-^1)+fib(n-^2)
)

log(fib(10))
log(fib(6))
"""

_BLOBBLE_CTRL_3 = """\
# OOP-Blobs with type
(pair|(first||null) (second||null) (contents|@(The Pair contains :first and :second)||inter) (sum|first+second||extra)|type(null))
(myPair|pair(1 2))
log(myPair,contents)
log(myPair,sum)
"""

_BLOBBLE_CTRL_4 = """\
(nums|listOf(^3 ^7 ^11))
log(listElement(nums ^1))
(mix|listOf(@(alpha) @(beta)))
(emit|(x|strOf()) log(x))
for(mix emit(index))
log(!false & (true " false))
"""


SPECS = {
    'pingul84021': (
        'pingul',
        'PinguL dynamically-typed functional/imperative language (var, first-class recursive func, if-else exprs, C-style bools, lists, print, no comments) / CPython WASI',
        'https://github.com/aziflaj/pingul',
        [
            (_PINGUL_CTRL_1, '55\n13\n'),
            (_PINGUL_CTRL_2, 'SQUARES: \n[1, 4, 9, 16, 25]\nSUM: \n15\n'),
            (_PINGUL_CTRL_3, 'Bond. James Bond!\n17\n6\n0\n11\nfalse\n-2\n3\n'),
            (_PINGUL_CTRL_4, '17\n[10, 20]\ntruthy\n'),
        ],
        [
            '// PinguL does not support comments\nprint("no");\n',
            'var x = 10 / 0;\nprint(x);\n',
            'print(missing_ident);\n',
        ],
    ),
    'f084021': (
        'F0',
        'F0 MiniML functional language (datatype ADTs, fun currying, fn lambdas, case matching, let, $ app, --/(* *) comments, @requires/@ensures contracts, print/printint) / CPython WASI',
        'https://github.com/ishantheperson/F0',
        [
            (_F0_CTRL_1, 'fib(2) = 1\nfib(3) = 2\nfib(4) = 3\nfib(5) = 5\nfib(6) = 8\n'),
            (_F0_CTRL_2, '55\n'),
            (_F0_CTRL_3, '720\nValidated 4\nNumbers must be positive\n'),
            (_F0_CTRL_4, 'F0-ML:112:5\n'),
        ],
        [
            '(*@requires 0 <= n && n < 17 @*)\n(*@ensures result > 0 @*)\nfun bad_fact n = -1\nval main = printint (bad_fact 6); 0\n',
            'val main = error "boom"; 0\n',
            'val main = printint missing_var; 0\n',
        ],
    ),
    'drlang84021': (
        'DRCompiler',
        'DR Language (#ATTACH, OFFICE, plan MORNING_COFFEE(), file/duration/note/status typed scopes, CHECK/REJECT, REWORK, CHECKLIST, SUBMIT, SHOW) / CPython WASI',
        'https://github.com/KhaledHamada331/DRCompiler',
        [
            (_DR_CTRL_1, 'Processing routine tasks\n10.5\ntrue\n'),
            (_DR_CTRL_2, '15\n720\n'),
            (_DR_CTRL_3, '16\ntrue\n'),
            (_DR_CTRL_4, '25\n10\nDR-ok\n'),
        ],
        [
            'plan other() { SHOW "no main"; }\n',
            'plan MORNING_COFFEE() { file x = "wrong_type"; SHOW x; }\n',
            'plan MORNING_COFFEE() { file x = 1; file x = 2; SHOW x; }\n',
        ],
    ),
    'blobble84021': (
        'blobble',
        'Blobble blob-oriented language ((name|value|type|visibility|sugar), ^int, @(str) with :var interpolation, if/while/for, OOP type(null), log, # comments) / CPython WASI',
        'https://github.com/ezberlin/blobble',
        [
            (_BLOBBLE_CTRL_1, 'My greeting is Hello, Blobble!!\n52\n'),
            (_BLOBBLE_CTRL_2, '55\n8\n'),
            (_BLOBBLE_CTRL_3, 'The Pair contains 1 and 2\n3\n'),
            (_BLOBBLE_CTRL_4, '7\nalpha\nbeta\ntrue\n'),
        ],
        [
            '(pair|(secret||null)|type(null))\n(p|pair(1))\nlog(p,secret)\n',
            'log(undefined_blob)\n',
            'log(@(unterminated)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84021a.py', k], tests, ref)
