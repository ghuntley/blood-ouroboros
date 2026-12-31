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


def emit_polysubml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('polysubml-demo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'polysubml89053')


def emit_artiquno(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'WRITE->[["' + _escape_c_double(left) + D + _escape_c_double(right) + '"]];\n'
    return _make_source(raw, prog, 'artiquno89053')


def emit_ago(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ago wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fun main(){\n    Trace.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'ago89053')


wrap = {
    'polysubml89053': emit_polysubml,
    'artiquno89053': emit_artiquno,
    'ago89053': emit_ago,
}


_POLYSUBML_CTRL_1 = """\
let rec fizzbuzz = fun i -> (
  print (if i % 3 == 0 then
    if i % 5 == 0 then
      "FizzBuzz"
    else
      "Fizz"
  else
    if i % 5 == 0 then
      "Buzz"
    else
      i
  );
  if i < 6 then
    fizzbuzz (i + 1)
  else
    0
);
fizzbuzz 1;

let vars = {mut i=0};
let sum = {mut s=0};
loop if vars.i >= 4 then `Break sum.s else (
  let i = vars.i <- vars.i + 1;
  sum.s <- sum.s + i;
  `Continue 0
);
print sum.s;
"""

_POLYSUBML_CTRL_2 = """\
let rec even = fun x -> if x == 0 then true else odd (x - 1)
    and odd = fun x -> if x == 0 then false else even (x - 1);
print even 6, odd 6, 9 == 9.0, 10 == 10;

let r = {mut a=3; mut b=8};
let old_a = r.a <- r.b <- r.a;
print old_a, r.a, r.b;

let tup = 42, true, "hello" ^ "!", 2.5 +. 1.5;
let (a, _, msg, f) = tup;
print a, msg, f;
"""

_POLYSUBML_CTRL_3 = """\
(* nested (* comment *) here *)
// line comment
let calculate_area = fun shape ->
  match shape with
  | `Circle {rad} -> rad *. rad *. 3.0
  | `Rectangle {length; height} -> length *. height;

let calculate_area2 = fun shape ->
  match shape with
  | `Square {len} -> len *. len
  | v -> calculate_area v;

let x = `Foo 0;
let m = match x with
| _ -> "world"
| `Foo _ -> "hello";

print calculate_area2 (`Circle {rad=2.0}), calculate_area2 (`Square {len=3.5}), m;
let inc = fun x -> x + 1;
let dbl = fun x -> x * 2;
print 5 |> inc |> dbl;
"""

_POLYSUBML_CTRL_4 = """\
let id: type t. t -> t =
  fun (type t) (x: t): t -> x;
let swap: type a b. a * b -> b * a =
  fun (type a b) (x: a, y: b): b * a -> (y, x);
let id_int: int -> int = id[t=int];
let p = begin
  let n = id_int 7;
  let q = swap ("ok", n);
  q
end;
print p._0, p._1, id 3.5;
"""

_ARTIQUNO_CTRL_1 = """\
// Loop and conditional parity check
@i=[[int(0)]];
LOOP(5){
    @i=[[@i+1]];
    IF[[@i%2==0]]{
        THEN->{
            WRITE->[[str(@i)+":even\n"]];
        }
        ELSE->{
            WRITE->[[str(@i)+":odd\n"]];
        }
    };
};
"""

_ARTIQUNO_CTRL_2 = """\
SPEED-VERYFAST;
WINDOW-X400Y400;
BG-R25G217B227;
COL-R255G123B0;
FILL-R255G255B0;
@acc=[[int(0)]];
BUNCH->step{
    >>10;
    ^^90;
    @acc=[[@acc+10]];
};
STARTFILL;
WIDTH->10;
<step>;
<step>;
<step>;
ENDFILL;
PU;
X-80Y-80;
PD;
TEXT(20)->[["SUN"]];
WRITE->[["acc="+str(@acc)+"\n"]];
"""

_ARTIQUNO_CTRL_3 = """\
@a=[[5*10]];
@b=[[int(3.9)]];
@c=[[float(2)+1.5]];
@d=[[int(sin(0)*10)]];
WRITE->[["a="+str(@a)+",b="+str(@b)+",c="+str(@c)+",d="+str(@d)+"\n"]];
"""

_ARTIQUNO_CTRL_4 = """\
@x=[[int(7)]];
@y=@x;
@sum=[[0]];
LOOP(3){
    @sum=[[@sum+@y]];
};
WRITE->[["sum="+str(@sum)]];
WRITE->[[":done\n"]];
"""

_AGO_CTRL_1 = """\
fun add(a as int, b as int) as int {
    return a + b
}

fun main() {
    var f = new add(3, 4)
    Trace.print(f())
    var total = 0
    for (var i = 0; i < 4; ++i) {
        total = total + i
    }
    Trace.print("total=" + total)
}
"""

_AGO_CTRL_2 = """\
class Animal {
    metaclass {
        fun foo() {
            Trace.print("Animal.foo")
        }
    }
}

class Cat from Animal {
    metaclass {
        override foo() {
            Trace.print("Cat.foo")
        }
    }
}

class C {
    i as int
    fun new(i as int) {
        this.i = i
    }
    fun add(a as int, b as int) as int {
        return this.i + a + b
    }
}

fun apply(op like add, a as int, b as int) {
    Trace.print(op(a, b))
}

fun main() {
    var t as classref = Cat
    t.foo()
    var c = new C(100)
    apply(c.add, 1, 2)
}
"""

_AGO_CTRL_3 = """\
fun f#1(i as int) {
    Trace.print("one:" + i)
}

fun f#2(i as int, j as int) {
    Trace.print("two:" + (i + j))
}

class Person {
    name as string
    fun name#get as string {
        return this.name
    }
    fun name#set(name as string) {
        this.name = name
    }
}

fun main() {
    f(5)
    f#2(1, 2)
    var p = new Person() with {
        .name = "John"
    }
    Trace.print(p.name)
    p.name = 'Jane'
    Trace.print(p.name)
}
"""

_AGO_CTRL_4 = """\
fun worker() {
    Trace.print("wait notify")
    await
    Trace.print("resume f")
}

fun main() {
    var c = fork worker()
    sleep(10)
    c.notify()
    var arr = [10, 20, 30]
    for (var i = 0; i < arr.size(); ++i) {
        Trace.print(arr[i])
    }
}
"""


SPECS = {
    'polysubml89053': (
        'polysubml-demo',
        'PolySubML ML-like language (structural subtyping, records/mut/<-, tuples, variants/match, loop/Break/Continue, let rec, generics, print) / CPython WASI',
        'https://github.com/Storyyeller/polysubml-demo',
        [
            (_POLYSUBML_CTRL_1, '1\n2\nFizz\n4\nBuzz\nFizz\n6\n'),
            (_POLYSUBML_CTRL_2, 'true false false true\n3 8 3\n42 hello! 4.0\n'),
            (_POLYSUBML_CTRL_3, '12.0 12.25 hello\n12\n'),
            (_POLYSUBML_CTRL_4, '7 ok 3.5\n'),
        ],
        [
            'let r = {a=1}; r.a <- 2;\n',
            'match `Foo 1 with | `Bar x -> print x;\n',
            'print 1 + 2.0;\n',
        ],
    ),
    'artiquno89053': (
        'Artiquno-Language',
        'Artiquno Logo-inspired graphics/imperative language (@var=[[...]], WRITE->[[...]], IF/THEN/ELSE, LOOP, BUNCH macros, math/trig, turtle cmds) / CPython WASI',
        'https://github.com/Mainak-Deb/Artiquno-Language',
        [
            (_ARTIQUNO_CTRL_1, '1:odd\n2:even\n3:odd\n4:even\n5:odd\n'),
            (_ARTIQUNO_CTRL_2, 'acc=30\n'),
            (_ARTIQUNO_CTRL_3, 'a=50,b=3,c=3.5,d=0\n'),
            (_ARTIQUNO_CTRL_4, 'sum=21:done\n'),
        ],
        [
            'WRITE->[[@missing]];\n',
            '<missing_bunch>;\n',
            '@x=[[1/0]];\n',
        ],
    ),
    'ago89053': (
        'ago',
        'ago OOP/process-oriented language (fun-as-class/new, class/from/metaclass/override, for, #1/#2 overloads, #get/#set, fork/await/notify, Trace.print) / CPython WASI',
        'https://github.com/siphonlab/ago',
        [
            (_AGO_CTRL_1, '7\ntotal=6\n'),
            (_AGO_CTRL_2, 'Cat.foo\n103\n'),
            (_AGO_CTRL_3, 'one:5\ntwo:3\nJohn\nJane\n'),
            (_AGO_CTRL_4, 'wait notify\nresume f\n10\n20\n30\n'),
        ],
        [
            'fun child(){ await }\nfun main(){ var c = fork child() }\n',
            'fun main(){ Trace.print(missing_var) }\n',
            'fun helper(){ Trace.print("hi") }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89053a.py', k], tests, ref)
