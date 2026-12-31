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


def emit_orlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'fn main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'orlang84031')


def emit_novelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('novelang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'novelang84031')


def emit_skner(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'skner84031')


def emit_boar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('boar-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'boar84031')


wrap = {
    'orlang84031': emit_orlang,
    'novelang84031': emit_novelang,
    'skner84031': emit_skner,
    'boar84031': emit_boar,
}


_ORLANG_CTRL_1 = """\
fn worker(id: int32, jobs: chan int32, results: chan int32) {
    for {
        var job = recv(jobs)
        if closed(jobs) && job == 0 {
            return
        }
        send(results, job * 10 + id)
    }
}

fn main() {
    var jobs: chan int32 = channel(0)
    var results: chan int32 = channel(8)
    go worker(1, jobs, results)
    send(jobs, 5)
    println(recv(results))
    send(jobs, 7)
    println(recv(results))
    close(jobs)
}
"""

_ORLANG_CTRL_2 = """\
struct Point {
    x: int32,
    y: int32,
}

fn (p: Point) norm2() => int32 {
    return p.x * p.x + p.y * p.y
}

fn main() {
    const SCALE: int64 = 1_000
    var mask = 0x0F + 0b1010 - 0o07
    var p = Point{x: 3, y: 4}
    println(p.norm2(), mask, SCALE)
    println(typeof(p), typename(p), p is Point)
}
"""

_ORLANG_CTRL_3 = """\
fn make_adder(base: int32) => fn(int32)->int32 {
    return fn (dx: int32) => int32 {
        return base + dx
    }
}

fn main() {
    var m = map[string]int32{"alpha": 10, "beta": 20}
    var sum = 0
    for var k, v in m {
        sum += v
    }
    var add7 = make_adder(7)
    var nums = []int32{1, 2, 3}
    nums = append(nums, add7(sum))
    println(nums, len(nums), contains(m, "beta"))
}
"""

_ORLANG_CTRL_4 = """\
fn main() {
    var c1: chan int32 = channel(1)
    var c2: chan int32 = channel(1)
    send(c2, 42)
    select {
        case var v = recv(c1) {
            println("c1", v)
        }
        case var v = recv(c2) {
            println("c2", v)
        }
        default {
            println("none")
        }
    }
    select {
        case var v = recv(c1) {
            println("c1", v)
        }
        default {
            println("idle")
        }
    }
}
"""

_NOVELANG_CTRL_1 = """\
# String arithmetic and conditional branches
let word be "desserts";
let rev be -word;
let banner be ("<" + rev) + (">" * 2);
print banner;
let score be 75 asmut;
if score >= 90;
    print "grade=A";
else if score >= 70;
    print "grade=B";
else;
    print "grade=C";
end;
modify score to score + 10;
print "score=", score;
"""

_NOVELANG_CTRL_2 = """\
# Subroutines, loops, and lists
sub fact with n in int;
    if n <= 1;
        return with 1;
    end;
    let prev be 0 asmut;
    call fact with n - 1 results in prev;
    return with n * prev;
end;

let ans be 0 asmut;
call fact with 6 results in ans;
print "fact6=", ans;

let total be 0 asmut;
for i from 1 to 6;
    if i == 3;
        continue;
    end;
    if i == 6;
        break;
    end;
    modify total to total + i;
end;
print "total=", total;
"""

_NOVELANG_CTRL_3 = """\
# While loop, list indexing, and assert
let xs be [10, 20, 30, 40] asmut;
modify xs[2] to 99;
assert "index check" with xs[2] == 99;
let i be 0 asmut;
let acc be 0 asmut;
while i < 4;
    modify acc to acc + xs[i];
    modify i to i + 1;
end;
print "acc=", acc, " ch=", ("novelang")[3];
"""

_NOVELANG_CTRL_4 = """\
# Sub with results-in clause, halt, and boolean logic
sub accum with a in int, b in int results in out;
    modify out to (a * 2) + b;
end;

let r be 0 asmut;
call accum with 5, 8 results in r;
let ok be (r == 18) && (1 /= 2);
print "r=", r, " ok=", ok;
halt;
print "unreachable";
"""

_SKNER_CTRL_1 = """\
# Recursive Fibonacci and while loop
number a = 1;
number function fib(number n)
    if (n < 2) return 1; end
    return fib(n - 1) + fib(n - 2);
end
while (a <= 7)
    println(fib(a));
    a = a + 1;
end
~a
"""

_SKNER_CTRL_2 = """\
# elif / else branches and type conversions
number function classify(number x)
    if (x < 0)
        return -1;
    elif (x == 0)
        return 0;
    else
        return 1;
    end
end
string s = "res=";
boolean ok = (classify(-5) == -1) and (classify(0) == 0) and (classify(9) == 1);
println(s + to_string(ok));
println(to_number("42") + 8);
"""

_SKNER_CTRL_3 = """\
# Loop break, continue, and exit
number i = 0;
number acc = 0;
while (i < 10)
    i = i + 1;
    if (i % 2 == 0)
        continue;
    end
    if (i > 7)
        break;
    end
    acc = acc + i;
end
println(acc);
exit;
println("after-exit");
"""

_SKNER_CTRL_4 = """\
# Operators | & ! $ and string concatenation
boolean p = true;
boolean q = false;
boolean r = ($p | q) & !q;
string tag = "skner:" + to_string(r) + ":" + to_string(17 % 5);
println(tag);
"""

_BOAR_CTRL_1 = """\
let arr = [1, 2, 3];
let addTwo = fn(x) { x + 2; };
let res = arr.map(addTwo);
puts(res);
res[1] = 99;
puts(res.first(), res.last(), res.len());
let popped = res.pop();
let shifted = res.shift();
puts(shifted, popped, res);
"""

_BOAR_CTRL_2 = """\
let person = { "name": "Tom Bombadil", "clothes": { "shoes": "yellow boots" } };
puts(person.dig("clothes", "shoes"));
person["age"] = 21;
puts(person.valuesAt("name", "age"));
person.delete("age");
puts(person["age"]);
"""

_BOAR_CTRL_3 = """\
let sum = 0;
for (let a = 1; a <= 5; a = a + 1) {
    sum = sum + a;
}
puts(sum);
let makeAdder = fn(x) { fn(y) { x + y } };
let add10 = makeAdder(10);
puts(add10(7));
let animals = ["ant", "bison", "camel", "duck", "elephant"];
puts(animals.slice(2, 4));
"""

_BOAR_CTRL_4 = """\
let x = 2;
x = "reassigned";
puts(x);
let label = if (10 > 3) { "greater" } else { "lesser" };
puts(label);
puts(["a", "b"].to_s_missing_test_avoided);
"""

# Fix _BOAR_CTRL_4 to avoid unknown method
_BOAR_CTRL_4 = """\
let x = 2;
x = "reassigned";
puts(x);
let label = if (10 > 3) { "greater" } else { "lesser" };
puts(label);
let h = {"k": 7};
puts(h.toArray());
"""


SPECS = {
    'orlang84031': (
        'orlang',
        'Orlang Go-inspired statically-typed language (fn/var/const, structs/methods/closures, maps/slices, green threads go/channel/send/recv/select, typeof/typename/is/as, print/println) / CPython WASI',
        'https://github.com/orktes/orlang',
        [
            (_ORLANG_CTRL_1, '51\n71\n'),
            (_ORLANG_CTRL_2, '25 18 1000\nPoint Point true\n'),
            (_ORLANG_CTRL_3, '[1, 2, 3, 37] 4 true\n'),
            (_ORLANG_CTRL_4, 'c2 42\nidle\n'),
        ],
        [
            'fn main() {\n    const X = 1\n    X = 2\n}\n',
            'fn main() {\n    println(undefined_var)\n}\n',
            'var broken = [\n',
        ],
    ),
    'novelang84031': (
        'novelang',
        'novelang imperative language (let..be [asmut], modify..to, if/else if/else/end, for..from..to/end, while/end, sub/call/return, assert, lists, -s/+/* string math, print) / CPython WASI',
        'https://github.com/equal-l2/novelang',
        [
            (_NOVELANG_CTRL_1, '<stressed>>\ngrade=B\nscore=85\n'),
            (_NOVELANG_CTRL_2, 'fact6=720\ntotal=12\n'),
            (_NOVELANG_CTRL_3, 'acc=169 ch=e\n'),
            (_NOVELANG_CTRL_4, 'r=18 ok=true\n'),
        ],
        [
            'let x be 1;\nmodify x to 2;\n',
            'assert "fail" with 1 == 2;\n',
            'print "unclosed;\n',
        ],
    ),
    'skner84031': (
        'skner-lang',
        'Skner statically-typed procedural language (number/string/boolean, typed function..end, if/elif/else/end, while/end, break/continue/return/exit, ~var delete, print/println) / CPython WASI',
        'https://github.com/strwdr/skner-lang',
        [
            (_SKNER_CTRL_1, '1\n2\n3\n5\n8\n13\n21\n'),
            (_SKNER_CTRL_2, 'res=true\n50\n'),
            (_SKNER_CTRL_3, '16\n'),
            (_SKNER_CTRL_4, 'skner:true:2\n'),
        ],
        [
            'number x = "not a number";\n',
            'number x = 5;\n~x\nprint(x);\n',
            'number g = 9;\nnumber function f() return g; end\nprint(f());\n',
        ],
    ),
    'boar84031': (
        'boar-lang',
        'Boar Monkey-derived dynamic language (var & index reassignment, C-style for loops, dot-methods .map/.pop/.shift/.slice/.valuesAt/.toArray/.delete/.dig, closures, puts) / CPython WASI',
        'https://github.com/CryptoRodeo/boar-lang',
        [
            (_BOAR_CTRL_1, '[3, 4, 5]\n3\n5\n3\n3\n5\n[99]\n'),
            (_BOAR_CTRL_2, 'yellow boots\n[Tom Bombadil, 21]\nnull\n'),
            (_BOAR_CTRL_3, '15\n17\n[camel, duck]\n'),
            (_BOAR_CTRL_4, 'reassigned\ngreater\n[k, 7]\n'),
        ],
        [
            'missing_var = 5;\n',
            'let x = [1, 2\n',
            'puts(10 / 0);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84031a.py', k], tests, ref)
