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


def emit_brightml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bright-ml wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'val _ = print_endline "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'brightml91005')


def emit_crag(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Crag wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import "stdlib" as std;\n'
        'fn main() -> i32 {\n'
        '    std.io.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'crag91005')


def emit_kylu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kylu wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'kylu91005')


wrap = {
    'brightml91005': emit_brightml,
    'crag91005': emit_crag,
    'kylu91005': emit_kylu,
}


_BRIGHTML_CTRL_1 = """\
// Mutually-recursive datatypes and functions
datatype tree =
  | Leaf of int
  | Node of int * forest

and forest =
  | Forest of list tree

val rec max t = match t with
  | Leaf n     -> n
  | Node(n, f) -> Int.max n $ max_forest f
end

and max_forest f = match f with
  | Forest []       -> 0
  | Forest(t :: ts) -> Int.max (max t) $ max_forest $ Forest ts
end

val sample = Node(4, Forest [Leaf 3, Node(9, Forest [Leaf 2, Leaf 7])])
val _ =
  if max sample == 9
  then print_endline "max=9"
  else print_endline "bad"
"""

_BRIGHTML_CTRL_2 = """\
// F-ing modules, destructive substitution, pack/unpack, and functors
module Monoid = struct
  signature S = sig
    type t
    val empty : t
    val `<>` : t -> t -> t
  end
end

module StrMonoid = struct
  type t = string
  val empty = ""
  val `<>` a b = a ++ b
end

module ListOps : sig
  val fold 'a : pack (Monoid.S where type t = 'a) -> list 'a -> 'a
end = struct
  val fold 'a m xs =
    let module M = unpack m : Monoid.S where type t = 'a in
    fold_left M.`<>` M.empty xs
end

val packed = pack StrMonoid : Monoid.S where type t = string
val joined = ListOps.fold packed ["alpha", "-", "beta", "-", "gamma"]
val _ = print_endline joined
"""

_BRIGHTML_CTRL_3 = """\
// Monomorphic mutable refs + binding operators
module IntListRef = Ref.Make {type t = list int}
val r = IntListRef.make []
val xs = 2 :: IntListRef.get r
val _ = IntListRef.set r $ List.map (fun n -> n * 3) (1 :: xs)
val out_xs = IntListRef.get r

val `val+` x f =
  match x with
    | None   -> None
    | Some v -> f v
  end

val prod a b =
  val+ x = a in
  val+ y = b in
  Some $ x * y

val _ =
  match (out_xs, prod (Some 3) (Some 4), prod (Some 3) None) with
    | ([3, 6], Some 12, None) -> print_endline "ref-bind-ok"
    | _ -> print_endline "mismatch"
  end
"""

_BRIGHTML_CTRL_4 = """\
// Explicit polymorphism, fact, open struct, and function pattern matching
val rec fact n =
  if 0 < n
  then n * fact (n - 1)
  else 1

val id 'a (x : 'a) = x

open struct
  datatype tag = TNum of int
  val unwrap = function
    | TNum n -> n
  end
end

val _ =
  let val v = id (unwrap (TNum (fact 5))) in
  if v == 120
  then print_endline "fact5=120"
  else print_endline "err"
"""


_CRAG_CTRL_1 = """\
import "stdlib" as std;

fn fib(n: i32) -> i32 {
    let a: i32 = 0;
    let b: i32 = 1;
    let temp: i32;
    for (let i: i32 = 0; i < n; i++) {
        temp = a + b;
        a = b;
        b = temp;
    }
    return b;
}

fn main() -> i32 {
    if (fib(10) == 89) {
        std.io.println("fib10=89");
    } else {
        std.io.println("fib-bad");
    }
    return 0;
}
"""

_CRAG_CTRL_2 = """\
import "stdlib" as std;

enum MathError(i32) { DivisionByZero = 0 }

fn divide(a: i32, b: i32) -> i32!MathError {
    if (b == 0) {
        return! MathError:DivisionByZero;
    }
    return a / b;
}

fn divide_twice(a: i32, b: i32) -> i32!MathError {
    let once = try divide(a, b);
    let twice = try divide(once, b);
    return twice;
}

fn min_max(a: i32, b: i32) -> (i32, i32) {
    return if (a < b) (a, b) else (b, a);
}

fn main() -> i32 {
    let a = divide(10, 2) catch 0;
    let b = divide_twice(100, 0) catch |err| -1;
    let mm = min_max(7, 3);
    if (a == 5 && b == -1 && mm.0 == 3 && mm.1 == 7) {
        std.io.println("err-tuple-ok");
    } else {
        std.io.println("fail");
    }
    return 0;
}
"""

_CRAG_CTRL_3 = """\
import "stdlib" as std;

struct Vec2<T> {
    x: T,
    y: T,
}

struct Node<T> {
    value: T,
    next: *Node<T>,

    static fn new<T>(value: T) -> Node<T> {
        return Node::<T>{ value: value, next: null };
    }

    fn append(self: *Node<T>, node: *Node<T>) -> void {
        let current = self;
        while (current.next != null) {
            current = current.next;
        }
        current.next = node;
    }
}

fn main() -> i32 {
    let v: Vec2<f64> = Vec2::<f64>{ x: 3.0, y: 4.0 };
    let head = Node.new::<i32>(1);
    let second = Node.new::<i32>(2);
    let third = Node.new::<i32>(3);
    head.append(&second);
    head.append(&third);
    let sum: i32 = head.value + head.next.value + head.next.next.value;
    if (sum == 6 && v.x + v.y == 7.0) {
        std.io.println("struct-list-ok");
    }
    return 0;
}
"""

_CRAG_CTRL_4 = """\
import "stdlib" as std { arraylist { ArrayList } };

fn is_even(x: i64) -> bool {
    return x % 2 == 0;
}

fn main() -> i32 {
    let name: str = "crag";
    let first: u8 = name[0];
    let greeting = std.string.concat("Hello, ", name);
    let pred: fn(i64) -> bool = &is_even;
    let list = ArrayList.new::<i64>();
    list.append(1);
    list.append(4);
    let first_even = list.find(pred) catch -1;
    if (first == 99 && name.len == 4 && first_even == 4) {
        std.io.println(greeting);
    }
    return 0;
}
"""


_KYLU_CTRL_1 = """\
a <- 2
if (a < 5){ write("less than 5") }, if (a < 10){ write("less than 10") }{ write("10 or greater!") }
q <- 3
var <- if (q > 5){ 4 }{ 9 }
write(var)

xs <- [1, 3, 5, 7, 9]
write(xs:[3], xs:[1, 3, 1])

c <- 0
loop cond (c < 3){
    write(c)
    c <-+ 1
}

w <- loop iter (x, [1, 2])(y, [4, 5]){ x + y }
write(w)
"""

_KYLU_CTRL_2 = """\
struct <- obj(arg1, arg2, arg3){
    arg4 <- "hello"
    substruct <- obj(a){
        incr <- obj(){ @a <-+ 1  write(@a) }
        decr <- obj(){ @a <-- 1  write(@a) }
    }
}
foo <- struct(2, 5, 6):substruct(3)
foo:incr()
foo:incr()
foo:decr()

fns <- [1, "e", True, obj(a, b, c){ out(a + b - c) }, [], 12]
res <- (fns:[3])(1, 3, 5)
write(res)
"""

_KYLU_CTRL_3 = """\
Length <- obj(cm){
    extend <- obj(length){
        @cm += length
    }
    ADD <- obj(other){
        out(Length(@cm + other:cm))
    }
}
l1 <- Length(300)
l2 <- Length(422)
l1:extend(50)
l3 <- l1 + l2
write(toInt(l3:cm / 100), "meters", l3:cm % 100, "cm")

caught <- (Error("INVALIDOPERATION", "+", "a", "b")):expect(INVALIDOPERATION){
    write("caught invalid op")
    42
}
write(caught)
"""

_KYLU_CTRL_4 = """\
v1 <- [1, 2, 3]
v2 <- [4, 5, 6]
write(dot(v1, v2))
write(product([2, 3, 4]))
write(det([[4, 7], [2, 6]]))
write(similar([1, 2, 3], [2, 3, 4]))
write(in(2, v1) <+> (<!> False) <^> False)
"""


SPECS = {
    'brightml91005': (
        'bright-ml',
        'Bright ML statically-typed ML with F-ing modules (val/val rec/and, datatype/bottom, signature/module/functor, where type :=, pack/unpack, Ref.Make, match, val+, print_endline) / CPython WASI',
        'https://github.com/elpinal/bright-ml',
        [
            (_BRIGHTML_CTRL_1, 'max=9\n'),
            (_BRIGHTML_CTRL_2, 'alpha-beta-gamma\n'),
            (_BRIGHTML_CTRL_3, 'ref-bind-ok\n'),
            (_BRIGHTML_CTRL_4, 'fact5=120\n'),
        ],
        [
            'val _ = print_endline missing_var\n',
            'val _ = match 3 with | 1 -> print_endline "one" | 2 -> print_endline "two" end\n',
            'val _ = print_endline 42\n',
        ],
    ),
    'crag91005': (
        'Crag',
        'Crag statically-typed C/Zig-inspired systems language (import, fn, let, for/while/if-else, structs/methods/static fn, generics & ::<T>, enums, T!E error unions/try/catch, tuples, str, ArrayList, std.io.println) / CPython WASI',
        'https://github.com/captainexpo/Crag',
        [
            (_CRAG_CTRL_1, 'fib10=89\n'),
            (_CRAG_CTRL_2, 'err-tuple-ok\n'),
            (_CRAG_CTRL_3, 'struct-list-ok\n'),
            (_CRAG_CTRL_4, 'Hello, crag\n'),
        ],
        [
            'fn helper() -> i32 { return 1; }\n',
            'import "stdlib" as std;\nfn main() -> i32 { std.io.println(missing_sym); return 0; }\n',
            'import "stdlib" as std;\nfn main() -> i32 { std.io.println(123); return 0; }\n',
        ],
    ),
    'kylu91005': (
        'Kylu',
        'Kylu minimalistic scripting language (<- assignment, unified numbers, strings, lists/slicing/linear-algebra, if/comma-elif, loop cond/iter, obj/out/@attr/:prop, expect/Error, operator overloading, write) / CPython WASI',
        'https://github.com/Azhaoli/Kylu',
        [
            (_KYLU_CTRL_1, 'less than 5\n9\n7 [3, 5, 7]\n0\n1\n2\n[[5, 6], [6, 7]]\n'),
            (_KYLU_CTRL_2, '4\n5\n4\n-1\n'),
            (_KYLU_CTRL_3, '7 meters 72 cm\ncaught invalid op\n42\n'),
            (_KYLU_CTRL_4, '32\n24\n10\n[2, 3]\nTrue\n'),
        ],
        [
            'Error("INVALIDOPERATION", "+", "a", "b")\n',
            'write("w" + 3)\n',
            'write(missing_symbol)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91005a.py', k], tests, ref)
