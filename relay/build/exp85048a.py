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


def _escape_c_single(s):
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


def _escape_py_str(s):
    return _escape_c_single(s)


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


def emit_bytevm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ByteVM wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'bytevm85048')


def emit_aktua(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('aktua wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'aktua85048')


def emit_canvas(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'canvas85048')


def emit_nald(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nald wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "out('" + _escape_c_single(left) + D + _escape_c_single(right) + "')\n"
    return _make_source(raw, prog, 'nald85048')


def emit_caelum(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Caelum-Interpreter wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'caelum85048')


def emit_lulu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lulu wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(console.log "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'lulu85048')


def emit_limelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LimeLangInterpreted wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'limelang85048')


wrap = {
    'bytevm85048': emit_bytevm,
    'aktua85048': emit_aktua,
    'canvas85048': emit_canvas,
    'nald85048': emit_nald,
    'caelum85048': emit_caelum,
    'lulu85048': emit_lulu,
    'limelang85048': emit_limelang,
}


# --- Positive controls ---

_BYTEVM_CTRL_1 = """\
// Variables, strings, and arithmetic
let name = "world";
print "hello, " + name;
let a = 6;
let b = 7;
print a * b;
print 10 / 4;
print 17 % 5;
"""

_BYTEVM_CTRL_2 = """\
/* Recursive function and if/else */
fun fact(n) {
    if (n <= 1) return 1;
    return n * fact(n - 1);
}
print fact(5);
"""

_BYTEVM_CTRL_3 = """\
// While loop and lexical block shadowing
let i = 0;
while (i < 3) {
    print i;
    i = i + 1;
}
let x = "global";
{
    let x = "local";
    print x;
}
print x;
"""

_BYTEVM_CTRL_4 = """\
// Comparisons, truthiness, short-circuit logic, and nil
print 1 == 1;
print 1 == "1";
print !false;
print true or (1 / 0 == 0);
let empty;
print empty;
if (0) print "zero_truthy"; else print "zero_falsey";
"""

_AKTUA_CTRL_1 = """\
// Vectors, matrices, @ matmul, .T, .shape, slicing, and equality
let a = [1, 2, 3]
let M = [1, 2, 3; 4, 5, 6]
print(M @ a)
print(a @ a)
print(M.shape)
print(M[:, -2:])
print(M[1] == [4, 5, 6])
"""

_AKTUA_CTRL_2 = """\
// Functions, Runge-Kutta step, for loop, linspace, zeros
fn f(t, h) { 2 * t }
fn rk4(f, t, y, dt) {
  let k1 = f(t, y)
  let k2 = f(t + dt/2, y + dt/2 * k1)
  let k3 = f(t + dt/2, y + dt/2 * k2)
  let k4 = f(t + dt, y + dt * k3)
  y + dt/6 * (k1 + 2*k2 + 2*k3 + k4)
}
let t = linspace(0, 2, 5)
let h = zeros([len(t)])
for i in range(1, len(t)) {
  h[i] = rk4(f, t[i-1], h[i-1], t[i] - t[i-1])
}
print("Final: " + h[-1])
"""

_AKTUA_CTRL_3 = """\
// Polynomials, transfer functions, complex numbers, broadcasting
let p = poly([1, 2, 3])
print(p(2))
let s = poly([0, 1])
let G = 1 / (s + 1)
print(abs(G(complex(0, 0))))
let a = [1, 2, 3]
print(a.T * a)
"""

_AKTUA_CTRL_4 = """\
// Built-in ODE solver module
import("ode")
fn deriv(t, s) { [s[1], -s[0]] }
let t = linspace(0, 1, 3)
let res = rk4(deriv, t, [1, 0])
print(res.shape)
print(res[0, 0])
"""

_CANVAS_CTRL_1 = """\
# Functions, recursion, invoke, lambdas, and printf
def factorial(num){
    if(num <= 1){
        ret 1;
    }
    ret num * factorial(num - 1);
}
def addFive(function){
    ret invoke(function) + 5;
}
print(invoke(factorial, 5));
printf("Result: %s\\n", addFive(def(){ret 4;}));
"""

_CANVAS_CTRL_2 = """\
# Conditionals, logical operators, and compound assignments
score = 75;
score += 10;
base = 2;
base ^= 4;
if(score >= 90){
    print("Excellent");
}elif(score >= 50 && base == 16){
    print("Good:" + to_str(base));
}else{
    print("Bad");
}
"""

_CANVAS_CTRL_3 = """\
# Loops: repeat, while, and foreach over array
total = 0;
repeat(4){
    total += 2;
}
items = [1, 3, 5];
foreach(item in items){
    total += item;
}
k = 0;
while(k < 2){
    k += 1;
}
printf("total=%d,k=%d\\n", total, k);
"""

_CANVAS_CTRL_4 = """\
# Type conversion and string concatenation
x = to_num("12") + 8;
s = "val=" + to_str(x);
print(s);
"""

_NALD_CTRL_1 = """\
loc a = 4
var b = 6
var c = 'String'
loc f = ['H', 'W']
out('Hello, world!')
out(a + b)
out(c)
out(f[1])
"""

_NALD_CTRL_2 = """\
loc a = 2
if a == 1 do
  out('Y')
elsif a == 2 do
  out('M')
else
  out('N')
end
if a == 2 do out('inline') else out('other')
"""

_NALD_CTRL_3 = """\
func add(a, b) -> out(a + b)
func mul2(x)
  var r = x * 2
  out(r)
end
add(4, 2)
mul2(9)
"""

_NALD_CTRL_4 = """\
for i = 1 to 3 do
  out(i)
end
var n = 2
while n > 0 do
  out(n)
  n = n - 1
end
"""

_CAELUM_CTRL_1 = """\
# Variables, const, binary ops, and string coercion #
const base = 2;
let x = base ^ (2 + (5 % 2));
print("x=" + x);
let laugh = "Ha" * 3;
print(laugh);
let cut = "Hey" * 2.9;
print(cut);
"""

_CAELUM_CTRL_2 = """\
# Functions, call keyword, for loop with break/continue #
function add(x, y){
  return x + y;
}
let s = call add(10, 25);
print("sum=" + s);
for(let i = 0; i < 7; i = i + 1;){
  if(i == 2){
    continue;
  }
  if(i == 5){
    break;
  }
  print("" + i);
}
"""

_CAELUM_CTRL_3 = """\
# Arrays, typeOf, repeat, and do-while #
let size = 3;
array <size> numbers = [7];
numbers[1] = 8;
print(numbers[0] + numbers[1] + numbers[2]);
print(typeOf(numbers));
repeat(2){
  print("r");
}
let j = 0;
do{
  print("d" + j);
  j = j + 1;
}while(j < 2);
"""

_CAELUM_CTRL_4 = """\
# Frames, new, and field typeOf #
frame Person {
  let name = "";
  let age = 0;
}
let max = new Person;
max.name = "Max";
max.age = 18;
print(max.name + " is " + max.age);
print(typeOf(max));
print(typeOf(max.name));
"""

_LULU_CTRL_1 = """\
(defun factorial (n)
  (if (eq n 0)
      1
    (mul n (factorial (dec n)))))
(console.log (factorial 5))
"""

_LULU_CTRL_2 = """\
(let nums (range 1 6))
(let evens (filter (lambda (x) (eq (mod x 2) 0)) nums))
(let doubled (map (lambda (x) (mul x 2)) evens))
(console.log (join "-" doubled))
(console.log (reduce (lambda (acc x) (add acc x)) 0 doubled))
"""

_LULU_CTRL_3 = """\
(let d (dict (list "a" 1) (list "b" 2)))
(let d2 (assoc (dissoc d "a") "c" 3))
(let fl (fromList (list (list "k" 9))))
(console.log (concat "len=" (length (list 10 20 30)) ",sum=" (add (inc 4) (dec 7))))
(console.log d2)
(console.log fl)
"""

_LULU_CTRL_4 = """\
(defun Person (name age)
  (let this.name name)
  (let this.age age)
  ())
(console.log (new Person "Kiki" 12))
(console.log (and (lt 2 5) (xor (gt 3 1) (gte 1 2))))
"""

_LIMELANG_CTRL_1 = """\
# Variables, lists, dicts, extend, and for-to-step loop
var listA = [1, 2]
var listB = [3, 4]
extend(listA, listB)
var dict1 = {id: 0, firstName: "Lime", lastName: "Lang"}
var total = 0
for i = 0 to 10 step 5 {
    var total = total + len(listA)
    print(dict1["lastName"])
}
print(total)
"""

_LIMELANG_CTRL_2 = """\
# While loop with break/continue and foreach over dict
var j = 0
while j < 10 {
    var j = j + 2
    if j == 2 {
        continue
    }
    print(j)
    if j == 6 {
        break
    }
}
var obj = {name: "Applebees", color: "red"}
foreach key in obj {
    print(obj[key])
}
"""

_LIMELANG_CTRL_3 = """\
# Functions, if/elif/else, and logic
fun add(a, b) {
    return a + b
}
var res = add(5, 5)
print(res)
var tv = 2
if tv == 1 and 15 == 15 {
    print("if")
} elif tv == 2 or 10 == 69 {
    print("elif")
} else {
    print("else")
}
print(2 ^ 3)
"""

_LIMELANG_CTRL_4 = """\
# Type predicates, list ops, and multiline string
var xs = [10, 20]
append(xs, 30)
var popped = pop(xs, 1)
print(popped)
print(is_number(42))
print(is_string("hi"))
print(is_list(xs))
print(is_function(len))
var ms = \"\"\"line1
line2\"\"\"
print(ms)
"""


SPECS = {
    'bytevm85048': (
        'ByteVM',
        'ByteVM stack-bytecode language (let/fun/return/if-else/while/blocks/print, IEEE-754 numbers, strings/booleans/nil) / CPython WASI',
        'https://github.com/kingsleychenlab/ByteVM',
        [
            (_BYTEVM_CTRL_1, 'hello, world\n42\n2.5\n2\n'),
            (_BYTEVM_CTRL_2, '120\n'),
            (_BYTEVM_CTRL_3, '0\n1\n2\nlocal\nglobal\n'),
            (_BYTEVM_CTRL_4, 'true\nfalse\ntrue\ntrue\nnil\nzero_truthy\n'),
        ],
        [
            'print missing_var;\n',
            'print 1 / 0;\n',
            'let x = ;\n',
        ],
    ),
    'aktua85048': (
        'aktua',
        'Aktua control-systems & numerical computing language (let/fn/for-in/vectors/matrices/@ matmul/poly/TF/complex/print) / CPython WASI',
        'https://github.com/marciorvneto/aktua',
        [
            (_AKTUA_CTRL_1, '[14, 32]\n14\n[2, 3]\n[2, 3; 5, 6]\ntrue\n'),
            (_AKTUA_CTRL_2, 'Final: 4\n'),
            (_AKTUA_CTRL_3, '17\n1\n[1, 2, 3; 2, 4, 6; 3, 6, 9]\n'),
            (_AKTUA_CTRL_4, '[3, 2]\n1\n'),
        ],
        [
            'print(missing_var)\n',
            'print([1, 2] @ [1, 2, 3])\n',
            'let x =\n',
        ],
    ),
    'canvas85048': (
        'CanvasLanguage',
        'Canvas dynamically-typed functional/imperative language (vars/arrays/if-elif-else/while-repeat-foreach/def-ret-invoke/lambdas/print-printf) / CPython WASI',
        'https://github.com/YousefAhmed-365/CanvasLanguage',
        [
            (_CANVAS_CTRL_1, '120\nResult: 9\n'),
            (_CANVAS_CTRL_2, 'Good:16\n'),
            (_CANVAS_CTRL_3, 'total=17,k=2\n'),
            (_CANVAS_CTRL_4, 'val=20\n'),
        ],
        [
            'error("Invalid Execution...");\n',
            'print(missing_var);\n',
            'print("unterminated);\n',
        ],
    ),
    'nald85048': (
        'Nald',
        'Nald imperative scripting language (loc/var/out/if-elsif-else/func/for-to/while/lists/single-quoted strings) / CPython WASI',
        'https://github.com/remtii/Nald',
        [
            (_NALD_CTRL_1, 'Hello, world!\n10\nString\nW\n'),
            (_NALD_CTRL_2, 'M\ninline\n'),
            (_NALD_CTRL_3, '6\n18\n'),
            (_NALD_CTRL_4, '1\n2\n3\n2\n1\n'),
        ],
        [
            'out(missing_var)\n',
            'out(1 / 0)\n',
            "if true do\nout('unclosed')\n",
        ],
    ),
    'caelum85048': (
        'Caelum-Interpreter',
        'Caelum scripting language (let/const/#...# comments/if-else/repeat-for-while-do-while/function-call-return/array/frame-new/typeOf/print) / CPython WASI',
        'https://github.com/ch-xedt/Caelum-Interpreter',
        [
            (_CAELUM_CTRL_1, 'x=8\nHaHaHa\nHeyHey\n'),
            (_CAELUM_CTRL_2, 'sum=35\n0\n1\n3\n4\n'),
            (_CAELUM_CTRL_3, '15\nARRAYTYPE\nr\nr\nd0\nd1\n'),
            (_CAELUM_CTRL_4, 'Max is 18\nFRAMETYPE\nSTRINGTYPE\n'),
        ],
        [
            'const pi = 3; pi = 4;\n',
            'array <2> bad = [1, "oops"];\n',
            '# unterminated comment\n',
        ],
    ),
    'lulu85048': (
        'lulu',
        'lulu Lisp-like S-expression language (let/if/defun/lambda/new/console.log/arithmetic-logic/list-dict-map-filter-reduce) / CPython WASI',
        'https://github.com/jasonliang-dev/lulu',
        [
            (_LULU_CTRL_1, '120\n'),
            (_LULU_CTRL_2, '4-8\n12\n'),
            (_LULU_CTRL_3, 'len=3,sum=11\n{ b: 2, c: 3 }\n{ k: 9 }\n'),
            (_LULU_CTRL_4, "Person { name: 'Kiki', age: 12 }\ntrue\n"),
        ],
        [
            '(console.log (div 1 0))\n',
            '(console.log missing_sym)\n',
            '(add 1 2\n',
        ],
    ),
    'limelang85048': (
        'LimeLangInterpreted',
        'LimeLang imperative language (var/# comments/lists-dicts/for-to-step/while/foreach/fun-return/if-elif-else/print) / CPython WASI',
        'https://github.com/noahgarrett/LimeLangInterpreted',
        [
            (_LIMELANG_CTRL_1, 'Lang\nLang\n8\n'),
            (_LIMELANG_CTRL_2, '4\n6\nApplebees\nred\n'),
            (_LIMELANG_CTRL_3, '10\nelif\n8\n'),
            (_LIMELANG_CTRL_4, '20\n1\n1\n1\n1\nline1\nline2\n'),
        ],
        [
            'print(missing_var)\n',
            'print(1 / 0)\n',
            'if 1 == 1 {\nprint(1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85048a.py', k], tests, ref)
