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


def emit_archie(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'archie84027')


def emit_nc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NC-NeuroConsole wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'nc84027')


def emit_clike(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'main() -> int {\n    output("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n    return 0;\n}\n'
    return _make_source(raw, prog, 'clike84027')


def emit_vyd(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'vyd84027')


wrap = {
    'archie84027': emit_archie,
    'nc84027': emit_nc,
    'clike84027': emit_clike,
    'vyd84027': emit_vyd,
}


_ARCHIE_CTRL_1 = """\
class Person (name, yearOfBirth) {
    this.age = () => {
      return currentYear - yearOfBirth;
    }

    this.apply = () => {
        return "Person (" + name + ")"
    }

    this.+ = (years) => {
        return new Person(name, yearOfBirth + years)
    }

    this.+= = (years) => {
        this.yearOfBirth = this.yearOfBirth + years
    }
}

currentYear = 2016
freddie = new Person("Freddie", 2000)

println(freddie.age())
println(freddie())

freddie.name = "Freddie Poser"
println(freddie())

newFreddie = freddie + 1
println(freddie.yearOfBirth)
println(newFreddie.yearOfBirth)

freddie += 2
println(freddie.yearOfBirth)
println(newFreddie.yearOfBirth)
"""

_ARCHIE_CTRL_2 = """\
makeCounter = (start) => {
    count = start
    return (delta) => {
        count = count + delta
        return count
    }
}

c1 = makeCounter(10)
c2 = makeCounter(100)
println(c1(3))
println(c1(5))
println(c2(7))
"""

_ARCHIE_CTRL_3 = """\
fib = (n) => {
    if (n < 2) {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

i = 0
while (i <= 7) {
    print(fib(i))
    if (i < 7) {
        print(",")
    }
    i = i + 1
}
println("")
"""

_ARCHIE_CTRL_4 = """\
class Vec2 (x, y) {
    this.+ = (other) => {
        return new Vec2(x + other.x, y + other.y)
    }
    this.apply = (scale) => {
        return x * scale + y * scale
    }
}

a = new Vec2(3, 4)
b = new Vec2(10, 20)
c = a + b
println(c.x)
println(c.y)
println(c(2))
"""

_NC_CTRL_1 = """\
let total = 0

for value in range(1, 5):
  set total = total + value

fn double(value):
  ret value * 2

if total == 10:
  print double(total)
else:
  print "Unexpected result"
"""

_NC_CTRL_2 = """\
let name = "Tristan"
let score = 10
let items = ["wood", "stone", "iron"]
let player = {"name": name, "score": score}

set score = score + 5
print player.name
print items[0]

if score >= 15:
  print "Level up"
elif score > 0:
  print "Keep going"
else:
  print "No score"

repeat 3 times:
  print "step"

for item in items:
  print item
"""

_NC_CTRL_3 = """\
fn fib(n):
  if n < 2:
    ret n
  ret fib(n - 1) + fib(n - 2)

let out = []
let i = 0
while i < 8:
  out.append(fib(i))
  set i = i + 1

print out
print out[2:6]
"""

_NC_CTRL_4 = """\
fn sum_even(limit):
  let acc = 0
  for k in range(1, limit + 1):
    if k % 2 != 0:
      continue
    if k > 10:
      break
    set acc = acc + k
  ret acc

print sum_even(15)
print "ok" if sum_even(6) == 12 else "bad"
"""

_CLIKE_CTRL_1 = """\
#include std

quicksort<T>(tab [*]T) {
    partition(tab [*]T) -> int {
        pivot := tab[tab.size - 1];
        p := 0;
        for tab {
            if (it < pivot) {
                swap(it, tab[p]);
                p += 1;
            }
        }
        swap(tab[p], tab[tab.size - 1]);
        return p;
    }

    if tab.size > 1 {
        p := partition(tab);
        quicksort(tab[0 : p - 1]);
        quicksort(tab[p + 1 : tab.size - 1]);
    }
}

main() -> int {
    nums := [9, 3, 7, 1, 8, 2, 5];
    quicksort(nums);
    for e, i := nums {
        outputln("idx ", i, " = ", e);
    }
    return 0;
}
"""

_CLIKE_CTRL_2 = """\
#include std

main() -> int {
    x := 3.7;
    outputln(i16(x));
    outputln(<i16>(x));

    tab := ['a', 'b', 'c', 'd'];
    y := <i32>(tab);
    outputln(y);

    divide(a int, b int) -> ?int {
        if b == 0 then return error;
        else return a / b;
    }

    b := divide(3, 0) onerror return 0;
    outputln("unreachable");
    return 0;
}
"""

_CLIKE_CTRL_3 = """\
main() -> int {
    divide(a int, b int) -> ?int {
        if b == 0 then return error(-2);
        else return a / b;
    }

    a := 1;
    b := 2;
    c := divide(10, 0) onerror {
        a = b = 0;
    } onsuccess {
        b *= 5;
    }
    outputln(a, ":", b);

    d := divide(12, 3) onerror {
        a = 99;
    } onsuccess {
        b = 42;
    }
    outputln(d, ":", b);

    elements := [1, 2, 3];
    for elements {
        it = index * 2;
    }
    for e := elements {
        output(e);
    }
    outputln("");
    return 0;
}
"""

_CLIKE_CTRL_4 = """\
main() -> int {
    for i := [1, 2, 3] {
        output(i);
        for j := [4, 5, 6] {
            output(j);
            if j == 5 then break i;
        }
    }
    outputln("");

    hits := 0;
    bump() -> bool {
        hits += 1;
        return true;
    }

    if false && bump() {}
    outputln("short=", hits);
    if false &&& bump() {}
    outputln("long=", hits);

    ptr := alloc int(6);
    val := $ptr;
    raw := @val;
    $raw = val * 7;
    outputln("ptr=", val);
    return 0;
}
"""

_VYD_CTRL_1 = """\
i32 prev1 = 1;
i32 prev2 = 0;

i32 fib = 12;
i32 curr;
for (i32 i = 0; i <= fib; i = i + 1) {
    if (i > 2) {
        curr = prev1 + prev2;
        prev2 = prev1;
        prev1 = curr;
        print(curr);
        print("\\n");
    }
}
"""

_VYD_CTRL_2 = """\
i32 var1;
var1 = 10;
i32 var2 = 15;
str str_var1;
str_var1 = "test";

if var1 < var2 {
    print(str_var1 + ":lt\\n");
} else if var1 == var2 {
    print("eq\\n");
} else {
    print("gt\\n");
}
print(var1 + var2);
print("\\n");
"""

_VYD_CTRL_3 = """\
i32 acc = 0;
i32 k = 0;
while (k < 10) {
    k = k + 1;
    if (k % 2 == 0) {
        continue;
    }
    if (k > 7) {
        break;
    }
    acc = acc + k;
}
print(acc);
print("\\n");
"""

_VYD_CTRL_4 = """\
i32 a = -12;
i32 b = 5;
print(a / b);
print(",");
print(a % b);
print(",");
print(!(a == b) && (b != 0));
print("\\n");
"""


SPECS = {
    'archie84027': (
        'Archie',
        'Archie dynamically-typed C/Scala-inspired OOP/functional language (class, this, closures =>, apply(), operator overloading +/+=, new, if/else, while, return, println/print) / CPython WASI',
        'https://github.com/vogon101/Archie',
        [
            (_ARCHIE_CTRL_1, '16\nPerson (Freddie)\nPerson (Freddie Poser)\n2000\n2001\n2002\n2001\n'),
            (_ARCHIE_CTRL_2, '13\n18\n107\n'),
            (_ARCHIE_CTRL_3, '0,1,1,2,3,5,8,13\n'),
            (_ARCHIE_CTRL_4, '13\n24\n74\n'),
        ],
        [
            'println(missing_var);\n',
            'freddie = 42;\nfreddie();\n',
            'class Bad(a) { this.x = a }\nb = new Bad();\n',
        ],
    ),
    'nc84027': (
        'NC-NeuroConsole',
        'NeuroConsole (NC) two-space-indented scripting language (let/set, fn/ret, if/elif/else, for-in, repeat N times, while, break/continue, lists, dicts, slicing, print) / CPython WASI',
        'https://github.com/tristanmeinhardt-png/NC-NeuroConsole',
        [
            (_NC_CTRL_1, '20\n'),
            (_NC_CTRL_2, 'Tristan\nwood\nLevel up\nstep\nstep\nstep\nwood\nstone\niron\n'),
            (_NC_CTRL_3, '[0, 1, 1, 2, 3, 5, 8, 13]\n[1, 2, 3, 5]\n'),
            (_NC_CTRL_4, '30\nok\n'),
        ],
        [
            '\tlet x = 1\nprint x\n',
            'print missing_var\n',
            'if True:\n    print 1\n',
        ],
    ),
    'clike84027': (
        'CLikeLanguage',
        'CLikeLanguage C++/D-like language (typed/generic functions, :=, slices [*]T, i16(x) vs bit-cast <i16>(x), error/onerror/onsuccess, for it/index, labeled break, alloc/@/$, &&&/|||, output/outputln) / CPython WASI',
        'https://github.com/PiotrTrawinski/CLikeLanguage',
        [
            (_CLIKE_CTRL_1, 'idx 0 = 1\nidx 1 = 2\nidx 2 = 3\nidx 3 = 5\nidx 4 = 7\nidx 5 = 8\nidx 6 = 9\n'),
            (_CLIKE_CTRL_2, '3\n-26214\n1684234849\n'),
            (_CLIKE_CTRL_3, '0:0\n4:42\n024\n'),
            (_CLIKE_CTRL_4, '145\nshort=0\nlong=1\nptr=42\n'),
        ],
        [
            'divide(a int, b int) -> ?int { return error(-2); }\nmain() -> int { divide(1, 0); return 0; }\n',
            'main() -> int { outputln(missing_var); return 0; }\n',
            'main() -> int { arr := [1, 2]; outputln(arr[5]); return 0; }\n',
        ],
    ),
    'vyd84027': (
        'vydlang',
        'vydlang statically-typed C-like scripting language (i32/str declarations and assignments, arithmetic/relational/logical ops, if/else if/else, while, for, break/continue, print) / CPython WASI',
        'https://github.com/nhrx1337/vydlang',
        [
            (_VYD_CTRL_1, '1\n2\n3\n5\n8\n13\n21\n34\n55\n89\n'),
            (_VYD_CTRL_2, 'test:lt\n25\n'),
            (_VYD_CTRL_3, '16\n'),
            (_VYD_CTRL_4, '-2,-2,1\n'),
        ],
        [
            'i32 x = "oops";\nprint(x);\n',
            'print(undeclared);\n',
            'i32 x = 10 / 0;\nprint(x);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84027a.py', k], tests, ref)
