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


def emit_zinc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zinc wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'zinc81000')


def emit_dorpn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main():\n'
        '    printOut("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'dorpn81000')


def emit_ferrum(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ferrum wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'use fe::print\n\n'
        'fn main()\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        ';\n'
    )
    return _make_source(raw, prog, 'ferrum81000')


def emit_pumlhorse(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pumlhorse wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = (
        'name: Relay\n'
        'steps:\n'
        '  - log: "' + el + D + er + '"\n'
    )
    return _make_source(raw, prog, 'pumlhorse81000')


def emit_wyn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Wyn wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'wyn81000')


def emit_glslscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GLSLScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'void main() {\n'
        '    if (ThreadId == 0) {\n'
        '        println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'glslscript81000')


wrap = {
    'zinc81000': emit_zinc,
    'dorpn81000': emit_dorpn,
    'ferrum81000': emit_ferrum,
    'pumlhorse81000': emit_pumlhorse,
    'wyn81000': emit_wyn,
    'glslscript81000': emit_glslscript,
}


# --- Positive controls & negative checks ---

_ZINC_CTRL_1 = """\
struct S {
    p: *Int
}

fn add_mul(a: Int, b: Int) -> Int {
    return (a + b) * 2;
}

fn main() {
    let s1: S = { .p = box 21_i }:S;
    let s2 = s1;
    let res = add_mul(*s2.p, 4_i);
    if res > 40_i {
        println(res);
    } else {
        println(0);
    }
}
"""

_ZINC_CTRL_2 = """\
fn main() {
    let p1: *String = box String::new();
    let p2: *String = p1;
    p1.push_str("hello");
    p1.push_str(" zinc");
    println(*p2);
}
"""

_ZINC_CTRL_3 = """\
fn main() {
    let mut vec = (type Vec<Int>)::from(&[1_i, 2_i, 3_i] as Slice<Int>);
    for i in vec {
        vec.push(4_i);
        println(i);
    }
    println(vec);
}
"""

_ZINC_CTRL_4 = """\
fn main() {
    let mut p1: *UInt = box 1_u;
    let b1 = &*p1;
    println(*b1);
    p1 = box 2_u;
    println(*b1);
    println(*p1);
}
"""

_DORPN_CTRL_1 = """\
func greetUser(name: String, count: Int) -> String:
    tag i = 0
    keep i < count:
        printOut("Hello, " + name + "! ")
        i += 1
    print("")
    return "Done (" + name + ")"

func _Start() -> Unit:
    tag target = "Dorpn"
    imm maxRuns = 2
    if maxRuns > 0:
        tag status = greetUser(target, maxRuns)
        print(status)
    else:
        print("Nothing to run.")
"""

_DORPN_CTRL_2 = """\
func fact(n: Int) -> Int:
    if n <= 1:
        return 1
    return n * fact(n - 1)

func main():
    imm res = fact(6)
    print(res)
"""

_DORPN_CTRL_3 = """\
Const fgGreen = "\\033[92m"
Const fgReset = "\\033[0m"

func main():
    printOut(fgGreen)
    printOut("OK")
    printOut(fgReset)
    print("!")
"""

_FERRUM_CTRL_1 = """\
use fe::print

fn largest(a: Integer, b: Integer, msg: String): Integer
    print(msg)
    return if a > b then a else b
;

fn main()
    const ans = largest(17, 42, "cmp")
    print(ans)
;
"""

_FERRUM_CTRL_2 = """\
use fe::print

fn main()
    const shared_name_1: $String = $"Adam"
    const shared_name_2: $String = $shared_name_1
    mut score: $mut Integer = $mut 10
    print(shared_name_2)
    print(#[1, 2, 3, 3] == #[1, 2, 3])
    print(#{ "one": 1, "one": 1 } == #{ "one": 1 })
    print(score)
;
"""

_FERRUM_CTRL_3 = """\
use fe::print

fn fact(n: Integer): Integer
    return if n <= 1 then 1 else n * fact(n - 1)
;

fn main()
    print(fact(5))
;
"""

_PUML_CTRL_1 = """\
name: Inline JS & Variables
functions:
  getMyInfo: return { name: 'John Smith', age: 25 }
  logMyInfo:
    - age
    - name
    - this.log('My name is ' + name + ' and I am ' + age + ' years old')
steps:
  - myInfo = getMyInfo
  - logMyInfo:
      name: $myInfo.name
      age: $myInfo.age
"""

_PUML_CTRL_2 = """\
name: Control Flow & Loops
functions:
  getLoopItems: return ["a", "b", "c"]
steps:
  - dayOfWeek = 6
  - if:
      value: ${ dayOfWeek == 5 }
      is true:
        - log: Friday
      is false:
        - if:
            value: ${ dayOfWeek == 6 || dayOfWeek == 0 }
            is true:
              - log: Weekend
            is false:
              - log: Weekday
  - repeat:
      times: 2
      steps:
        - log: tick
  - items = getLoopItems
  - for:
      each: item
      in: $items
      steps:
        - log: item=$item
"""

_PUML_CTRL_3 = """\
name: Assertions & JSON & Scenarios
functions:
  getObject: return { prop: 43 }
steps:
  - isTrue: ${5 == 7 - 2}
  - isFalse: ${Math.PI == 3}
  - areEqual:
      expected: men
      actual: ${"women".substr(2)}
  - contains:
      array:
        - game: horseshoe
          another: handgrenades
      value:
        game: horseshoe
      partial: true
  - obj = getObject
  - jsonString = toJson: $obj
  - log: $jsonString
  - newObj = fromJson: $jsonString
  - log: $newObj.prop
  - scenarios:
      base:
        user: alice
      cases:
        one:
          role: admin
        two:
          role: guest
      steps:
        - log: $user:$role
"""

_WYN_CTRL_1 = """\
fn double(x: int) -> int => x * 2

enum Shape {
    Circle(float),
    Point
}

struct User {
    name: string,
    fn greet(self) -> string {
        return "Hi ${self.name}"
    }
}

s = Shape.Circle(5)
r = match s {
    Shape.Circle(radius) => radius,
    Shape.Point => 0
}
u = User { name: "Wyn" }
print("${5 |> double} ${r} ${u.greet()} ${Shape.Circle.to_string()}")
"""

_WYN_CTRL_2 = """\
nums = [1, 2, 3, 4, 5]
doubled = nums.map((x) => x * 2)
total = doubled.reduce((a, b) => a + b, 0)
squares = [x * x for x in 1..=5]
print("${total} ${squares.join(",")}")
for i, v in ["a", "b"] {
    print("${i}:${v}")
}
"""

_WYN_CTRL_3 = """\
fn divide(a: int, b: int) -> Result<int, string> {
    if b == 0 { return Err("div0") }
    return Ok(a / b)
}

fn demo() {
    sb = StringBuilder.new()
    defer print("done")
    sb.append("ok:")
    res = divide(20, 4)
    val = match res {
        Ok(v) => v.to_string(),
        Err(e) => e
    }
    sb.append(val)
    print(sb.to_string().upper())
}

demo()
"""

_GLSL_CTRL_1 = """\
#include <file.glsl>
#include <parallel.glsl>

void main() {
    if (ThreadId == 0) {
        println(`threads=${ThreadLocalCount * ThreadGroupCount}`);
    }
    globalBarrier();
    if (ThreadGroupId < 2 && ThreadLocalId % 32 == 0) {
        println(`g=${ThreadGroupId} l=${ThreadLocalId}`);
    }
}
"""

_GLSL_CTRL_2 = """\
ThreadLocalCount = 1;
ThreadGroupCount = 1;

void main() {
    i32array a = i32{1, 2, 3};
    i32array b = i32{4, 5};
    i32array ab = i32concat(a, b);
    i32map h = i32hAlloc(256);
    i32hSet(h, 12891, 23);
    int sum = 0;
    for (int i = 0; i < ab.length; i++) {
        sum += ab[i];
    }
    println(concat(str(sum), ":", str(i32hGet(h, 12891) == 23)));
}
"""

_GLSL_CTRL_3 = """\
ThreadLocalCount = 1;
ThreadGroupCount = 1;

string fmt_vec(float x, float y, float z) {
    return str(vec3(x, y, z));
}

void main() {
    FREE_ALL(
        alloc_t buf = malloc(64);
        string s = concat("v=", fmt_vec(1, 2, 3), " p=", str(buf));
        println(s);
    )
}
"""


SPECS = {
    'zinc81000': (
        'zinc',
        'Zinc ARC systems language (struct/box/move/&*T/String/Vec CoW/for/println) / CPython WASI',
        'https://github.com/zinc-lang/zinc',
        [
            (_ZINC_CTRL_1, '50\n'),
            (_ZINC_CTRL_2, 'hello zinc\n'),
            (_ZINC_CTRL_3, '1\n2\n3\n[1,2,3,4,4,4]\n'),
            (_ZINC_CTRL_4, '1\n1\n2\n'),
        ],
        [
            'fn main() {\n    let p1: *Int = box 42_i;\n    let p2 = move p1;\n    println(*p1);\n}\n',
            'fn helper() {\n    println("no main");\n}\n',
        ],
    ),
    'dorpn81000': (
        'Dorpn',
        'Dorpn statically-typed indentation language (func/Const/tag/imm/if/keep/printOut/print) / CPython WASI',
        'https://github.com/Dorpn-hub/Dorpn',
        [
            (_DORPN_CTRL_1, 'Hello, Dorpn! Hello, Dorpn! \nDone (Dorpn)\n'),
            (_DORPN_CTRL_2, '720\n'),
            (_DORPN_CTRL_3, '\x1b[92mOK\x1b[0m!\n'),
        ],
        [
            'func main():\n    imm x = 1\n    x = 2\n',
            'func helper():\n    print("missing entry")\n',
        ],
    ),
    'ferrum81000': (
        'ferrum',
        'Ferrum language (use fe::print, fn...;, const/mut, $/$mut, #[] sets, #{} maps, if-then-else) / CPython WASI',
        'https://github.com/ferrum-lang/ferrum',
        [
            (_FERRUM_CTRL_1, 'cmp\n42\n'),
            (_FERRUM_CTRL_2, 'Adam\ntrue\ntrue\n10\n'),
            (_FERRUM_CTRL_3, '120\n'),
        ],
        [
            'use fe::print\nfn main()\n    const x = 1\n    x = 2\n;\n',
            'use fe::print\nfn main()\n    print("unclosed")\n',
        ],
    ),
    'pumlhorse81000': (
        'pumlhorse',
        'Pumlhorse YAML scripting/workflow language (functions/steps/log/$var/${expr}/if/repeat/for/scenarios/assertions/JSON) / CPython WASI',
        'https://github.com/pumlhorse/pumlhorse',
        [
            (_PUML_CTRL_1, 'My name is John Smith and I am 25 years old\n'),
            (_PUML_CTRL_2, 'Weekend\ntick\ntick\nitem=a\nitem=b\nitem=c\n'),
            (_PUML_CTRL_3, '{"prop":43}\n43\nalice:admin\nalice:guest\n'),
        ],
        [
            'name: Bad Assert\nsteps:\n  - isTrue: ${1 == 2}\n',
            'name: Missing Steps\ndescription: oops\n',
        ],
    ),
    'wyn81000': (
        'wyn',
        'Wyn compiled language (const/var/fn/=>/|>/enum/match/struct/closures/map/reduce/Result/defer/${...}/print) / CPython WASI',
        'https://github.com/wynlang/wyn',
        [
            (_WYN_CTRL_1, '10 5 Hi Wyn Circle\n'),
            (_WYN_CTRL_2, '30 1,4,9,16,25\n0:a\n1:b\n'),
            (_WYN_CTRL_3, 'OK:5\ndone\n'),
        ],
        [
            'const v = 2\nv = 3\nprint(v)\n',
            'fn broken(x: int) {\n    print(x)\n',
        ],
    ),
    'glslscript81000': (
        'glslscript',
        'GLSLScript compute-shader scripting language (ThreadId/ThreadGroupId/i32array/i32map/backtick templates/concat/println) / CPython WASI',
        'https://github.com/kig/glslscript',
        [
            (_GLSL_CTRL_1, 'threads=16384\ng=0 l=0\ng=0 l=32\ng=1 l=0\ng=1 l=32\n'),
            (_GLSL_CTRL_2, '15:true\n'),
            (_GLSL_CTRL_3, 'v=vec3(1, 2, 3) p=0\n'),
        ],
        [
            'void helper() {\n    println("no main");\n}\n',
            'void main() {\n    println("unclosed);\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81000a.py', k], tests, ref)
