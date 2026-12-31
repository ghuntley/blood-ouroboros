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


def emit_rufus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'module main\n'
        'import "fmt"\n'
        'func main() {\n'
        '    fmt.Printf("%s", ["' + _escape_c_double(left) + D + _escape_c_double(right) + '"])\n'
        '}\n'
    )
    return _make_source(raw, prog, 'rufus84049')


def emit_ally(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import sys as {console}\n'
        'console.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'ally84049')


def _emit_adpl_text(text, consts, body, idx_ref, needs_buf):
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == '\n':
            body.append('  new_line()')
            i += 1
            continue
        if ch == "'" or ord(ch) < 32 or ord(ch) == 127:
            needs_buf[0] = True
            body.append(f'  @CHAR p {ord(ch)}')
            body.append('  write(p 1)')
            i += 1
            continue
        j = i
        while j < n and text[j] != "'" and 32 <= ord(text[j]) < 127:
            j += 1
        chunk = text[i:j]
        cname = f's{idx_ref[0]}'
        idx_ref[0] += 1
        consts.append(f"const {cname} '{chunk}'")
        if j < n and text[j] == '\n':
            body.append(f'  writeln({cname})')
            j += 1
        else:
            body.append(f'  write({cname})')
        i = j


def emit_adpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    consts = [";;include static 'stdlib'"]
    body = []
    idx_ref = [0]
    needs_buf = [False]
    _emit_adpl_text(left, consts, body, idx_ref, needs_buf)
    consts.append(f"const t '{D}'")
    if right.startswith('\n'):
        body.append('  writeln(ptr(t) t.len)')
        right_rest = right[1:]
    else:
        body.append('  write(ptr(t) t.len)')
        right_rest = right
    _emit_adpl_text(right_rest, consts, body, idx_ref, needs_buf)
    head = ['fn main()']
    if needs_buf[0]:
        head.extend(['  const[1] _c', '  let p ptr(_c)'])
    prog = '\n'.join(consts + head + body + ['end']) + '\n'
    return _make_source(raw, prog, 'adpl84049')


def emit_cally(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'Main {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cally84049')


wrap = {
    'rufus84049': emit_rufus,
    'ally84049': emit_ally,
    'adpl84049': emit_adpl,
    'cally84049': emit_cally,
}


# --- Positive controls & negative checks ---

_RUFUS_CTRL_1 = """\
module main

import "fmt"

type Person struct {
    Name string
    Age  int
}

func main() {
    alice = Person{Name => "Alice", Age => 34}
    fmt.Printf("%s is age %d\\n", [alice.Name, alice.Age])
}
"""

_RUFUS_CTRL_2 = """\
module main

import "fmt"

func Map(items list[T?], fn func(T?) T?) list[T?] {
    mapOver(list[T?]{}, items, fn)
}

func mapOver(acc list[T?], list[T?]{head|tail}, fn func(T?) T?) list[T?] {
    mapOver(list[T?]{fn(head)|acc}, tail, fn)
}

func mapOver(acc list[T?], list[T?]{}, fn func(T?) T?) list[T?] {
    List.Reverse(acc)
}

func doubleIt(x int) int {
    x * 2
}

func main() {
    nums = list[int]{1, 2, 3, 4}
    doubled = Map(nums, doubleIt)
    fmt.Println(doubled)
}
"""

_RUFUS_CTRL_3 = """\
module main

import "fmt"

const Tag = :ok

func check(x int) atom {
    if x > 0 {
        :ok
    } else {
        :bad
    }
}

func main() {
    case check(5) {
    match :ok ->
        fmt.Println(Tag, "passed")
    match :bad ->
        fmt.Println("failed")
    }
    try {
        throw :boom
    } catch {
    match :boom ->
        fmt.Println("caught")
    } after {
        fmt.Println("done")
    }
}
"""

_RUFUS_CTRL_4 = """\
module main

import "fmt"

type Point tuple[X int, Y int, Z int]

func Echo(text string) string {
    text
}

func main() {
    pt = Point{X => 2, Y => 5, Z => -1}
    scores = map[atom]int{:a => 10, :b => 20}
    fmt.Println(Echo("hi"), pt.X + pt.Y + pt.Z, scores)
}
"""

_ALLY_CTRL_1 = """\
import sys as {console}

/* nested /* block */ comment */
def Person (var age, var year, {name}) {
    fun describe => name + ":" + age + ":" + year
}

obj p = Person(23, 1989, {name: 'Sultan'})
console.print(p.describe())
"""

_ALLY_CTRL_2 = """\
import sys as {console}

int a = 7
int b = a / 2
dec c = 7 / 2
flt d = flt('1.5') + 2.25
console.print(b, c, d, typeof d)
"""

_ALLY_CTRL_3 = """\
import sys as {console}

fun nums {
    yield 10
    yield 20
    yield 30
}

dec total = 0
for step of nums() {
    total += step
}
obj arr = [0, ...1..3]
console.print(total, sizeof arr, arr[3])
"""

_ALLY_CTRL_4 = r"""import sys as {console}

rex pat = #/a(\d)/g
str s = str.replace('a1-a2', pat, 'X$1')
str kind = switch typeof 100 {
    case 'object' => 'object'
    case 'number' => 'number'
    else => 'other'
}
console.print(s, rex.test(#/ell/i, 'HELLO'), kind)
"""

_ADPL_CTRL_1 = """\
;;include static 'stdlib'

fn fib(UINT n) UINT
  let x 0
  let y 1
  let i 0
  loop(i < n)
    let z x + y
    x y
    y z
    i++
  end
  ret x
end

fn main()
  let res fib(8)
  writeln(res)
end
"""

_ADPL_CTRL_2 = """\
;;include static 'stdlib'
;;define GREET 'Hello ADPL!'

const msg GREET

fn main()
  let p ptr(msg)
  write(p msg.len)
  new_line()
end
"""

_ADPL_CTRL_3 = """\
;;include static 'stdlib'

fn main()
  const[16] buf
  let p ptr(buf)
  @UINT p 42
  let p2 p + 4
  @UINT p2 99
  let a @UINT p
  let b @UINT p2
  if(a < b && true)
    writeln(a + b)
  else
    writeln(0)
  end
end
"""

_ADPL_CTRL_4 = """\
;;include static 'stdlib'

fn main()
  let ok true
  let fl false
  if(ok -| fl)
    write('O')
    write('K')
    new_line()
  end
end
"""

_CALLY_CTRL_1 = """\
// Functions and arithmetic
Main {
    x = 5;
    y = 10;
    print("sum=" + add(x, y) + "\\n");
}

func add(a, b) {
    return a + b;
}
"""

_CALLY_CTRL_2 = """\
Main {
    arr = [10, 20, 30, 40];
    total = 0;
    for(i=0; i < len(arr); i++) {
        total = total + arr[i];
    }
    print("total=" + total + " len=" + len("abcd") + "\\n");
}
"""

_CALLY_CTRL_3 = """\
Main {
    obj = { name: "Bob", age: 30 };
    k = 3;
    while(k > 0) {
        obj.age = obj.age + 1;
        k--;
    }
    if(obj.age == 33) {
        print(obj.name + ":" + obj.age + "\\n");
    } else {
        print("bad\\n");
    }
}
"""

_CALLY_CTRL_4 = """\
func fact(n) {
    if(n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

Main(args) {
    print(fact(6) + " div=" + (17 / 5) + " mod=" + (17 % 5) + "\\n");
}
"""


SPECS = {
    'rufus84049': (
        'rufus',
        'Rufus fault-tolerant language (module/import/func/multi-head pattern matching/atom/struct/tuple/list-map-set/case-match/try-catch-after/fmt.Printf) / CPython WASI',
        'https://github.com/rufus-lang/rufus',
        [
            (_RUFUS_CTRL_1, 'Alice is age 34\n'),
            (_RUFUS_CTRL_2, '[2, 4, 6, 8]\n'),
            (_RUFUS_CTRL_3, ':ok passed\ncaught\ndone\n'),
            (_RUFUS_CTRL_4, 'hi 6 {:a => 10, :b => 20}\n'),
        ],
        [
            'module main\nimport "fmt"\nconst X = 1\nfunc main() {\n    X = 2\n}\n',
            'module main\nimport "fmt"\nfunc main() {\n    x int = "wrong"\n}\n',
            'module main\nimport "fmt"\nfunc helper() int { 1 }\n',
        ],
    ),
    'ally84049': (
        'Ally',
        'Ally statically-typed language with semi-optional types (dec/int/flt/str/rex/obj/def/fun/var/nil/if/switch/for-of/try-catch/console.write) / CPython WASI',
        'https://github.com/thysultan/Ally',
        [
            (_ALLY_CTRL_1, 'Sultan:23:1989\n'),
            (_ALLY_CTRL_2, '3 3.5 3.75 float\n'),
            (_ALLY_CTRL_3, '60 4 3\n'),
            (_ALLY_CTRL_4, 'X1-X2 true number\n'),
        ],
        [
            'import sys as {console}\nconsole = 123\n',
            'import sys as {console}\nfun f { return 1 }\nf = 2\n',
            'import sys as {console}\ndec x = .5\nconsole.print(x)\n',
        ],
    ),
    'adpl84049': (
        'ADPL',
        'ADPL systems imperative language (;;include static stdlib/;;define/fn-ret-end/let/const/UINT-BOOL-CHAR-PTR/ptr/@TYPE/if-else/loop/write-writeln) / CPython WASI',
        'https://github.com/KatLuvsYa3/ADPL',
        [
            (_ADPL_CTRL_1, '21\n'),
            (_ADPL_CTRL_2, 'Hello ADPL!\n'),
            (_ADPL_CTRL_3, '141\n'),
            (_ADPL_CTRL_4, 'OK\n'),
        ],
        [
            'fn main()\n  writeln(42)\nend\n',
            ";;include static 'stdlib'\nfn helper()\n  writeln(1)\nend\n",
            ";;include static 'stdlib'\nfn main()\n  let x 10\n  x true\nend\n",
        ],
    ),
    'cally84049': (
        'Cally-Lang',
        'Cally-Lang C/JS-like imperative language (Main/func/return/arrays/objects/for/while/if-else/len/print) / CPython WASI',
        'https://github.com/Cally-P-cyber/Cally-Lang',
        [
            (_CALLY_CTRL_1, 'sum=15\n'),
            (_CALLY_CTRL_2, 'total=100 len=4\n'),
            (_CALLY_CTRL_3, 'Bob:33\n'),
            (_CALLY_CTRL_4, '720 div=3 mod=2\n'),
        ],
        [
            'func f() { return 1; }\n',
            'Main {\n    x = 5\n    print(x);\n}\n',
            'Main {\n    print(missing_var);\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84049a.py', k], tests, ref)
