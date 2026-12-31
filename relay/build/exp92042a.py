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


def _escape_dq(s):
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


def emit_toycs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('toy-language-csharp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_dq(left) + D + _escape_dq(right) + '"\n'
    return _make_source(raw, prog, 'toycs92042')


def emit_cabinet(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cabinet wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'show("' + _escape_dq(left) + D + _escape_dq(right) + '")\n'
    return _make_source(raw, prog, 'cab92042')


def emit_bijou(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bijou wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(println "' + _escape_dq(left) + D + _escape_dq(right) + '")\n'
    return _make_source(raw, prog, 'bijou92042')


def emit_enma(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ENMA_2.0 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() {\n'
        '    println("' + _escape_dq(left) + D + _escape_dq(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'enma92042')


wrap = {
    'toycs92042': emit_toycs,
    'cab92042': emit_cabinet,
    'bijou92042': emit_bijou,
    'enma92042': emit_enma,
}


# --- Positive controls ---

_TOYCS_CTRL_1 = """\
// Classes, inheritance, super, static methods, and dynamic fields
class Entity {
  sayHello(name) {
    print "entity says hello to " + name
  }
}

class User extends Entity {
  constructor(name, age) {
    this.name = name
    this.age = age
  }

  static test() {
    print "static works"
  }

  sayHello(name) {
    print "user says hello to " + name
    super.sayHello(name)
  }

  dump() {
    print this.name + ", " + this.age
  }
}

User.test()
const user = User("john", 20)
user.dump()
user.sayHello("world!")
"""

_TOYCS_CTRL_2 = """\
/* Closures, recursion, and block scoping */
fn makeCounter() {
  let i = 0
  fn count() {
    i = i + 1
    return i
  }
  return count
}

const count = makeCounter()
print count()
print count()

fn fibonacci(n) {
  if (n < 2) {
    return n
  }
  return fibonacci(n - 1) + fibonacci(n - 2)
}

print fibonacci(6)

const x = 10
{
  const x = 20
  print x
}
print x
"""

_TOYCS_CTRL_3 = """\
// Null coalescing (short-circuit), truthiness, mod, and loops
let hits = 0
fn bump() {
  hits = hits + 1
  return 99
}

const a = null ?? "fallback"
const b = 10 ?? bump()
const c = null ?? bump()
print a
print b
print c
print hits

print !!10
print !!0
print !!""
print !!null
print (17 mod 5)

let sum = 0
for (let i = 1; i <= 5; i = i + 1) {
  sum = sum + i
}
print sum
"""

_TOYCS_CTRL_4 = """\
// While loops, boolean operators, and uninitialized let
let unset
print unset
let n = 1
let prod = 1
while (n < 5) {
  if (n > 1 and n != 3) {
    prod = prod * n
  } else {
    if (n == 3 or false) {
      prod = prod + 10
    }
  }
  n = n + 1
}
print prod
"""


_CAB_CTRL_1 = """\
# Classes, exists as, minimal call, and string interpolation
class Grass():
 fn __init__(self, text:str):
  self.text = text

 fn say(self):
  show(self.text)

grass = Grass("Hello")
grass.say()

if Grass exists as class:
 show "is-class"
elif Grass exists as variable:
 show "is-var"
else:
 show "nope"

name = "Cabinet"
show(v"Hi, {name}!")
"""

_CAB_CTRL_2 = """\
# Loops (while/for/break/continue), scoping, and match
total = 0
i = 1
while i <= 10:
 if i % 2 == 0:
  i = i + 1
  continue
 total = total + i
 if i > 7:
  break
 i = i + 1
show total

vowels = 0
for c in "hello world":
 if c == "a" or c == "e" or c == "i" or c == "o" or c == "u":
  vowels = vowels + 1
show vowels

for tok in ["int", "ident", "other"]:
 match tok:
  case "int":
   show "number"
  case "ident":
   show "identifier"
  else:
   show "fallback"
"""

_CAB_CTRL_3 = """\
# Typed arithmetic promotion, recursion, list helpers, and maps
fn add_typed(a:num, b:num) -> num:
 return a + b

fn double(n):
 return n * 2

fn is_even(n):
 return n % 2 == 0

a:int = 40
b:dec = 2.5
c:num = add_typed(a, b)
show c

xs = [1, 2, 3, 4]
show map_list(xs, double)
show filter_list(xs, is_even)
show find(xs, is_even)

scope = map_new()
map_set(scope, "x", 42)
show map_get(scope, "x")
show map_has(scope, "y")
show map_keys(scope)
"""

_CAB_CTRL_4 = """\
# Assertions, try/catch, slicing, and string builtins
try:
 x = 10 / 0
catch Error as err:
 show "caught-div0"

try:
 assert 2 > 5, "bad-order"
catch Error as e2:
 show e2

nums = [10, 20, 30, 40]
append(nums, 50)
show nums[-1]
show nums[1:4]
show pop(nums)
show join(split(trim("  a,b,c  "), ","), "-")
"""


_BIJOU_CTRL_1 = """\
; Concurrent port counter example from spec
(def counter
  (fn (p n)
    (println n)
    (counter p (+ n (<- p)))))

(def score (spawn counter 0))
(-> score 15)
(-> score 10)
(-> score -2)
"""

_BIJOU_CTRL_2 = """\
; Recursion, TCO, and conditional implicit do
(def exponent
  "Return n to the power of e"
  (fn (n e)
    (if (= e 0)
      1
      (* (exponent n (- e 1)) n))))

(def sum-down
  (fn (n acc)
    (if (= n 0)
      acc
      (sum-down (- n 1) (+ acc n)))))

(println (exponent 2 8))
(println (sum-down 1000 0))
"""

_BIJOU_CTRL_3 = """\
; Quoted lists, nil behavior, do blocks, and sequence operations
(def items '(10 20 30))
(println (first items) " " (len items) " " (len (rest items)))
(println (nil 1 2 3))
(println (empty? nil) " " (empty? items))
(println (do (+ 1 2) (* 3 4)))
(if false
  (println "no")
  (println "else-1")
  (println "else-2"))
"""

_BIJOU_CTRL_4 = """\
; Higher-order closures and concurrent spawn greeting
(def make-adder
  (fn (x)
    (fn (y) (+ x y))))

(def add7 (make-adder 7))
(println (add7 35))

(spawn (fn (p who)
         (println "Hello, " who "!"))
       "World")
"""


_ENMA_CTRL_1 = """\
// Classes, fields, constructors, methods, forward declarations, and globals
class Dog {
  field name;
  field age;

  Dog(name_, age_) {
    name = name_;
    age = age_;
  }

  meth sound() {
    println("Bark!");
  }

  meth getname() {
    return name;
  }

  meth getage() {
    return age;
  }

  meth eat(food) {
    println(name, " has eaten ", food, ". Yammy!");
  }
}

func main();
func sum(a, b);
func foo();

var global_var = 0;

func main() {
  for (var i = 0; i < 5; i++) {
    foo();
  }

  println(sum(1 + 2, 5 - 6 / 3));
  println("Hello" + ", " + "world!");

  var a = 11;
  if (a > 10) {
    println("a is greater than 10");
  } else {
    println("a is not greater than 10");
  }

  println(a > 10);

  var mydog = Dog("Oliver", 5);
  println("Dog's name is ", mydog.getname(), ". It is ", mydog.getage(), " years old.");
  mydog.sound();
  mydog.eat("sandwich");
}

func foo() {
  println(++global_var);
}

func sum(a, b) {
  return a + b;
}
"""

_ENMA_CTRL_2 = """\
/* Recursive factorial and nested conditionals */
func fact(n) {
  if (n <= 1) {
    return 1;
  }
  return n * fact(n - 1);
}

func main() {
  println("6!=", fact(6));
  var x = 7;
  if (x % 2 == 0) {
    println("even");
  } else if (x > 5) {
    println("odd>5");
  } else {
    println("small");
  }
}
"""

_ENMA_CTRL_3 = """\
// Default constructor, field mutation, while loop, and boolean logic
class Box {
  field val;
  meth setVal(v) {
    val = v;
  }
  meth getVal() {
    return val;
  }
}

func main() {
  var b = Box();
  b.setVal(42);
  var i = 0;
  while (i < 3) {
    b.val = b.val + 1;
    i++;
  }
  println(b.getVal(), "|", (true && !false), "|", (false || 5 < 10));
}
"""

_ENMA_CTRL_4 = """\
// Prefix/postfix decrement, block scoping, and string escapes
func main() {
  var k = 10;
  var p = k--;
  var q = --k;
  {
    var k = 99;
    println(k);
  }
  println(p, "|", q, "|", k);
  println("a\\tb\\n\\"ok\\"");
}
"""


SPECS = {
    'toycs92042': (
        'toy-language-csharp',
        'Dynamically typed C#/JS-inspired OOP language (let/const, ?? null-coalescing, mod/and/or/! truthiness, { } scopes, if/else/while/for, fn/closures, class/extends/constructor/static/super, print stdout) / CPython WASI',
        'https://github.com/PoorlyDefinedBehaviour/toy-language-csharp',
        [
            (
                _TOYCS_CTRL_1,
                'static works\n'
                'john, 20\n'
                'user says hello to world!\n'
                'entity says hello to world!\n',
            ),
            (
                _TOYCS_CTRL_2,
                '1\n2\n8\n20\n10\n',
            ),
            (
                _TOYCS_CTRL_3,
                'fallback\n10\n99\n1\ntrue\nfalse\nfalse\nfalse\n2\n15\n',
            ),
            (
                _TOYCS_CTRL_4,
                'null\n48\n',
            ),
        ],
        [
            'const x\n',
            'const x = 1\nx = 2\n',
            'class U { static test() { print 1 } }\nconst u = U()\nu.test()\n',
            'print "bad\\qescape"\n',
        ],
    ),
    'cab92042': (
        'Cabinet',
        'Cabinet indentation-based Python/Rust-hybrid language (int/dec/num/str/bool/list/null/maps, minimal call show a, if/elif/else, while/for/match, fn/class, exists as, assert/try/catch, v"..." strings, show stdout) / CPython WASI',
        'https://github.com/karansharmamail404/Cabinet',
        [
            (
                _CAB_CTRL_1,
                'Hello\nis-class\nHi, Cabinet!\n',
            ),
            (
                _CAB_CTRL_2,
                '25\n3\nnumber\nidentifier\nfallback\n',
            ),
            (
                _CAB_CTRL_3,
                '42.5\n[2, 4, 6, 8]\n[2, 4]\n2\n42\nfalse\n["x"]\n',
            ),
            (
                _CAB_CTRL_4,
                'caught-div0\nbad-order\n50\n[20, 30, 40]\n50\na-b-c\n',
            ),
        ],
        [
            'x:int = 3.14\n',
            'y:dec = 3\n',
            'if true:\n\tshow "tab"\n',
            'break\n',
        ],
    ),
    'bijou92042': (
        'bijou',
        'Bijou Lisp-family functional language (; comments, ints/symbols/strings/lists/nil, def/fn/do/if, proper TCO, spawn/<-/-> concurrent ports, println stdout) / CPython WASI',
        'https://github.com/d11wtq/bijou',
        [
            (_BIJOU_CTRL_1, '0\n15\n25\n23\n'),
            (_BIJOU_CTRL_2, '256\n500500\n'),
            (_BIJOU_CTRL_3, '10 3 2\nnil\ntrue false\n12\nelse-1\nelse-2\n'),
            (_BIJOU_CTRL_4, '42\nHello, World!\n'),
        ],
        [
            '(println unknown_sym)\n',
            '(if true)\n',
            '(println "unclosed\n',
            '(/ 10 0)\n',
        ],
    ),
    'enma92042': (
        'ENMA_2.0',
        'ENMA 2.0 dynamically typed OOP/procedural language (func forward decls & main entry, var globals/locals, if/else/for/while, ++/--, class field/meth/constructors, variadic println stdout) / CPython WASI',
        'https://github.com/energyc0/ENMA_2.0',
        [
            (
                _ENMA_CTRL_1,
                '1\n2\n3\n4\n5\n6\n'
                'Hello, world!\n'
                'a is greater than 10\n'
                'true\n'
                "Dog's name is Oliver. It is 5 years old.\n"
                'Bark!\n'
                'Oliver has eaten sandwich. Yammy!\n',
            ),
            (
                _ENMA_CTRL_2,
                '6!=720\nodd>5\n',
            ),
            (
                _ENMA_CTRL_3,
                '45|true|true\n',
            ),
            (
                _ENMA_CTRL_4,
                '99\n10|8|8\na\tb\n"ok"\n',
            ),
        ],
        [
            'func helper() { println(1); }\n',
            'func add(a, b) { return a + b; }\nfunc main() { println(add(1)); }\n',
            'func main() { println(missing_var); }\n',
            'func main() { println(10 / 0); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92042a.py', k], tests, ref)
