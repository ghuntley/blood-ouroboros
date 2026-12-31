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


def emit_arith(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('arith wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'arith85024')


def emit_zeus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('zeus wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    if '{' in left or '{' in right:
        l_parts = left.split('{')
        r_parts = right.split('{')
        mid = '"' + _escape_c_double(l_parts[-1]) + D + _escape_c_double(r_parts[0]) + '"'
        expr_parts = []
        for p in l_parts[:-1]:
            expr_parts.append('"' + _escape_c_double(p) + '"')
            expr_parts.append('"{"')
        expr_parts.append(mid)
        for p in r_parts[1:]:
            expr_parts.append('"{"')
            expr_parts.append('"' + _escape_c_double(p) + '"')
        expr = ' .. '.join(expr_parts)
    else:
        expr = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"'
    prog = 'println(' + expr + ');\n'
    return _make_source(raw, prog, 'zeus85024')


def emit_kija(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kija wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'def main(args):\n'
        '  print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    )
    return _make_source(raw, prog, 'kija85024')


def emit_juli(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Juli-React wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'juli85024')


wrap = {
    'arith85024': emit_arith,
    'zeus85024': emit_zeus,
    'kija85024': emit_kija,
    'juli85024': emit_juli,
}


# --- Positive controls & negative checks ---

_ARITH_CTRL_1 = """\
// Array iteration, mutation, f-string interpolation, and conditionals from README
fn average(values: []f64) -> f64 {
    let total = 0.0;
    for value in values {
        total += value;
    }
    return total / f64(len(values));
}

fn main() {
    let scores = [80.0, 92.5, 77.0];
    scores[2] = 88.0;
    let avg = average(scores);
    print(f"count=${len(scores)} avg=${i64(avg)}");
    if avg >= 85.0 {
        print("high!");
    } else {
        print("keep going");
    }
}
"""

_ARITH_CTRL_2 = """\
// Recursion and checked integer arithmetic
fn fib(n: i64) -> i64 {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn main() {
    let r = [0; 4];
    for i in 0..4 {
        r[i] = fib(i + 5);
    }
    print(string(r[0]) + "," + string(r[3]));
}
"""

_ARITH_CTRL_3 = """\
// While loop, break, continue, and string-to-int conversion
fn main() {
    let i = 0;
    let sum = 0;
    while i < 20 {
        i += 1;
        if i % 2 == 0 {
            continue;
        }
        if i > 11 {
            break;
        }
        sum += i;
    }
    print(sum + i64("42"));
}
"""

_ZEUS_CTRL_1 = """\
// Procedures, recursion, and single-line if: ret syntax from README
proc fib(value){
    if(value < 2): ret value;
    ret fib(value - 1) + fib(value - 2);
}

let res = fib(9);
println("fib9={res}");
"""

_ZEUS_CTRL_2 = """\
// Mutable/immutable variables, arrays, dicts, string ops .. and **
let mut arr = array(10, 20, 30);
arr[1] = 99;
let d = dict("a" to 4, "b" to 7);
let s = "ha" ** 3;
println(s .. ":" .. arr[1] .. ":" .. d["b"] .. ":" .. arr.len());
"""

_ZEUS_CTRL_3 = """\
// For loop with stop/continue and try/catch/throw
proc failer(){
    throw "boom";
}

let mut sum = 0;
for(let i = 1; i <= 20; i += 1){
    if(i mod 2 != 0){
        continue;
    }
    if(i > 10){
        stop;
    }
    sum += i;
}

try{
    failer();
}catch err{
    println(err .. "=" .. sum);
}
"""

_KIJA_CTRL_1 = """\
// Linked list data type and inline conditional (or ... if) from README
data Link(element', next)

def cons(element', link):
  return new Link(element', link)

def length(link):
  1 + length(link.next) or 0 if link.next == null

def main(args):
  list = cons(2, cons("foo", cons(9, null)))
  print length(list)
  print list.next.element'
"""

_KIJA_CTRL_2 = """\
// HashMap with function value .apply() and while/if/end blocks from README
data HashMap(entries, hashFun)
data HashMapEntry(key', value', next)

def get(map, key'):
  index = map.hashFun.apply(key') % map.entries.length()
  entry = map.entries[index]
  while entry != null:
    if entry.key' == key':
      return entry.value'
    end
    entry = entry.next
  end
  return null

def put(map, key', value'):
  index = map.hashFun.apply(key') % map.entries.length()
  entry = map.entries[index]
  while entry != null:
    if entry.key' == key':
      entry.value' = value'
      return
    end
    entry = entry.next
  end
  map.entries[index] = new HashMapEntry(key', value', map.entries[index])

def identity(value):
  value

def main(args):
  map = new HashMap(new Array(16), identity)
  put(map, 17, "foo")
  put(map, 33, "bar")
  print get(map, 17) + ":" + get(map, 33)
"""

_KIJA_CTRL_3 = """\
// Arithmetic, if-else-end, and array mutation
def sum_arr(arr):
  i = 0
  total = 0
  while i < arr.length():
    if arr[i] % 2 == 0:
      total = total + arr[i] * 2
    else:
      total = total + arr[i]
    end
    i = i + 1
  end
  return total

def main(args):
  a = new Array(4)
  a[0] = 3
  a[1] = 4
  a[2] = 5
  a[3] = 6
  print sum_arr(a)
"""

_JULI_CTRL_1 = """\
# Typed functions, arrays, slicing, and string repetition from README
func calculateAdd(val1: number, val2: number) : number
{
  return val1 + val2;
}

var myarray = new [500, 1000, 2000, 4000];
print("-" * 5);
print(myarray[1:3]);
print(calculateAdd(myarray[0], myarray[-1]));
"""

_JULI_CTRL_2 = """\
# For-in over range, array, and string
var total = 0;
for(var i in range(1, 6)) {
  total = total + i;
}
var chars = "";
for(var ch in "Juli") {
  chars = chars + ch + ".";
}
print(chars + total);
"""

_JULI_CTRL_3 = """\
# While loop, conditionals, and modulo
var n = 1;
var acc = 1;
while(n <= 6) {
  if(n % 2 == 0) {
    acc = acc * n;
  }
  n = n + 1;
}
print(acc);
"""


SPECS = {
    'arith85024': (
        'arith',
        'Arith statically-typed compiled language (fn/let/bool/i32/i64/f32/f64/string/[]T/for-in/f-strings/print) / CPython WASI',
        'https://github.com/yunabe/arith',
        [
            (_ARITH_CTRL_1, 'count=3 avg=86\nhigh!\n'),
            (_ARITH_CTRL_2, '5,21\n'),
            (_ARITH_CTRL_3, '78\n'),
            (
                emit_arith('a"b\\c\nd\n' + D + '\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn helper() { print("no_main"); }\n',
            'fn main() { let x: i64 = "bad"; print(x); }\n',
            'fn main() { let x = 10 / 0; print(x); }\n',
        ],
    ),
    'zeus85024': (
        'zeus',
        'Zeus imperative language (let mut/proc/anon/array/list/dict/try-catch-throw/stop/mod/../**/println) / CPython WASI',
        'https://github.com/byteguy8/zeus',
        [
            (_ZEUS_CTRL_1, 'fib9=34\n'),
            (_ZEUS_CTRL_2, 'hahaha:99:7:3\n'),
            (_ZEUS_CTRL_3, 'boom=30\n'),
            (
                emit_zeus('a"b\\c{}d\n' + D + '\n').replace(D, 'Q'),
                'a"b\\c{}d\nQ\n',
            ),
        ],
        [
            'let x = 10;\nx = 20;\nprintln(x);\n',
            'println(missing_var);\n',
            'let x = 5 / 0;\nprintln(x);\n',
        ],
    ),
    'kija85024': (
        'kija',
        'Kija algorithmic teaching language (data/def/new Array/or-if/while-end/if-end/.apply/.length/print) / CPython WASI',
        'https://github.com/forax/kija',
        [
            (_KIJA_CTRL_1, '2\nfoo\n'),
            (_KIJA_CTRL_2, 'foo:bar\n'),
            (_KIJA_CTRL_3, '28\n'),
            (
                emit_kija('a"b\\c\nd\n' + D + '\n').replace(D, 'K'),
                'a"b\\c\nd\nK\n',
            ),
        ],
        [
            'def other(x):\n  print x\n',
            'def main(args):\n  print undefined_sym\n',
            'def main(args):\n  a = new Array(2)\n  print a[5]\n',
        ],
    ),
    'juli85024': (
        'Juli-React',
        'Juli scripting language (var/new []/slicing/for-in range/func typed params/while/if/string*int/print) / CPython WASI',
        'https://github.com/FrozenAssassine/Juli-React',
        [
            (_JULI_CTRL_1, '-----\n[1000, 2000]\n4500\n'),
            (_JULI_CTRL_2, 'J.u.l.i.15\n'),
            (_JULI_CTRL_3, '48\n'),
            (
                emit_juli('a"b\\c\nd\n' + D + '\n').replace(D, 'J'),
                'a"b\\c\nd\nJ\n',
            ),
        ],
        [
            'func add(a: number, b: number) : number { return a + b; }\nprint(add("bad", 2));\n',
            'print(missing_var);\n',
            'var x = 1 / 0;\nprint(x);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85024a.py', k], tests, ref)
