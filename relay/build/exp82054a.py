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


def _escape_liminal(s):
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
        elif c in ('#', '<', '>') or o < 32 or o == 127:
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


def emit_tony(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tony wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'tony82054')


def emit_ria(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ria wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ria82054')


def emit_lethargon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'putstr("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'lethargon82054')


def emit_morphyn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Morphyn wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'entity Relay {\n'
        '  event init {\n'
        '    emit log("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '  }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'morphyn82054')


def emit_gnscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'printInline "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'gnscript82054')


def emit_liminal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Liminal wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_liminal(left) + D + _escape_liminal(right) + '"\n'
    return _make_source(raw, prog, 'liminal82054')


def emit_voila(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Voila wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'voila82054')


wrap = {
    'tony82054': emit_tony,
    'ria82054': emit_ria,
    'lethargon82054': emit_lethargon,
    'morphyn82054': emit_morphyn,
    'gnscript82054': emit_gnscript,
    'liminal82054': emit_liminal,
    'voila82054': emit_voila,
}


# --- Positive controls & negative checks ---

_TONY_CTRL_1 = """\
(defproc (sum a b)
  (+ a b))

(print (sum 9 44))

(defproc (checklanguage name)
   (if (== name "Tony")
       "My Own LISP"
       "Another language"))

(print (checklanguage "Tony"))
"""

_TONY_CTRL_2 = """\
(defproc (mult-lambda-version a b callback)
    (callback (* a b)))

(mult-lambda-version 2 3 (lambda (r) (print r)))

((lambda (x) (print x)) "That's works!")
"""

_TONY_CTRL_3 = """\
(defproc (reduce-sum lst acc)
       (if (empty? lst)
         acc
         (reduce-sum
             (tail lst)
             (+ acc (head lst)))))

(print (reduce-sum (list 54 67 89) 0))
"""

_RIA_CTRL_1 = """\
#!/usr/bin/env ria
println('hello, world!');
var a;
println(typeof a);
a = "a";
println(typeof a);
a = 1;
println(typeof a);
"""

_RIA_CTRL_2 = """\
function makeAdder(base) {
  function inner(x) {
    base + x;
  }
  return inner;
}
val add10 = makeAdder(10);
println(add10(32));
char ch = "Z";
println(typeof ch);
"""

_RIA_CTRL_3 = """\
var nums = [2, 4, 6];
var arr = arrayof [1, 2, 3];
var mp = ['k1': 'v1', 'k2': 'v2'];
var sum = 0;
for (var i = 0; i < nums.length; i++) {
  sum = sum + nums[i] + arr[i];
}
println(sum + ":" + mp['k2']);
"""

_LETHARGON_CTRL_1 = """\
int fact(int n) {
    if (n == 0) { return 1; }
    return n * fact(n - 1);
}

putint(fact(10));
putstr("\\n");
"""

_LETHARGON_CTRL_2 = """\
int x = 99;
int *p = &x;
putint(*p);
putstr(":");
*p = 42;
putint(x);
putstr("\\n");
"""

_LETHARGON_CTRL_3 = """\
int buf = balloc(8);
int i = 0;
bstore(buf, 0, 79);
bstore(buf, 1, 75);
bstore(buf, 2, 0);
while (i < 2) {
    putint(bload(buf, i));
    putstr(" ");
    i = i + 1;
}
putstr(buf);
putstr("\\n");
"""

_MORPHY_CTRL_1 = """\
import "math"

entity BubbleSort {
  has data: pool[64, 25, 12, 22, 11]
  has n: 5
  has r: 0

  event init {
    emit log("Before:", data.at[1], data.at[2], data.at[3], data.at[4], data.at[5])
    emit self.outer(1) -> r
    emit log("After:", data.at[1], data.at[2], data.at[3], data.at[4], data.at[5])
  }

  event outer(p) {
    check p < n: {
      emit self.inner(1, n - p) -> r
      emit self.outer(p + 1) -> result
    }
  }

  event inner(i, lim) {
    check i <= lim: {
      data.at[i] -> a
      data.at[i + 1] -> b
      check a > b: {
        b -> data.at[i]
        a -> data.at[i + 1]
      }
      emit self.inner(i + 1, lim) -> result
    }
  }
}
"""

_MORPHY_CTRL_2 = """\
entity Enemy {
  has hp: 100
  has alive: true

  event init {
    emit self.take_damage(40) -> d
    emit self.take_damage(65) -> d
  }

  event take_damage(amount) {
    hp - amount -> hp
    emit log("HP:", hp)
    check hp <= 0: {
      false -> alive
      emit log("Enemy defeated", alive)
    }
  }
}
"""

_MORPHY_CTRL_3 = """\
entity Fib {
  has out: 0

  event init {
    emit self.calc(7) -> out
    emit log("fib7=", out)
  }

  event calc(n) {
    check n <= 1: {
      n -> res
    } else: {
      emit self.calc(n - 1) -> a
      emit self.calc(n - 2) -> b
      a + b -> res
    }
    res -> ret
  }
}
"""

_GNS_CTRL_1 = """\
function sumOfProperDivisors(n)
  total = 0
  for i = 1; i < n / 2 + 1; i = i + 1
    if n % i == 0
      total = total + i
    end
  end
return total

function areAmicableNumbers(a, b)
return (sumOfProperDivisors(a) == b) && (sumOfProperDivisors(b) == a)

if areAmicableNumbers(220, 284)
  print "amicable"
else
  print "no"
end
"""

_GNS_CTRL_2 = """\
function scope_test()
  i = 20
  for i = 0; i < 4; i = i + 1
    printInline i + " "
    i = i + 1
  end
  print "end:" + i
return void

scope_test()
print ("abc":toupper) + ":" + ([1, 2, 3]:reverse:tostring("-"))
"""

_GNS_CTRL_3 = """\
refbox keyValuePair
  guarded secret = 7
  exposed key = 0
  exposed value = 0
  function getSecret()
  return secret
end

kv = create keyValuePair
kv.key = "e"
kv.value = kv.getSecret() + 94
print kv.key + "=" + kv.value + ":" + (kv:hasfield("key"))
"""

_LIMINAL_CTRL_1 = """\
let x = 6
let y = 7
print x*y
"""

_LIMINAL_CTRL_2 = """\
let val_a = 10
let val_b = 25
print val_a+val_b
"""

_LIMINAL_CTRL_3 = """\
let q = 9
print "AB"+q+@[1,1]
###################
"""

_VOILA_CTRL_1 = """\
# compute factorial iteratively
n = 5;
acc = 1;
i = 1;
while (i <= n) {
  acc = acc * i;
  i = i + 1;
}
print(acc);
"""

_VOILA_CTRL_2 = """\
def classify(x) {
  if (x < 0) {
    return "neg";
  } elif (x == 0) {
    return "zero";
  } else {
    return "pos";
  }
}
print(classify(-3), classify(0), classify(4));
"""

_VOILA_CTRL_3 = """\
xs = [2, 3, 4];
total = 0;
for v in xs {
  total = total + v ** 2;
}
flag = (total == 29) and not False;
print(total, flag);
"""


SPECS = {
    'tony82054': (
        'tony',
        'Tony LISP dialect (defproc/lambda/if/list/head/tail/empty?/print) / CPython WASI',
        'https://github.com/carlosmorette/tony',
        [
            (_TONY_CTRL_1, '53\nMy Own LISP\n'),
            (_TONY_CTRL_2, "6\nThat's works!\n"),
            (_TONY_CTRL_3, '210\n'),
        ],
        [
            '(print unknown_var)\n',
            '(defproc (bad a b)\n',
        ],
    ),
    'ria82054': (
        'ria',
        'Ria JVM scripting language (var/val/char/function/typeof/arrayof/list/map/println) / CPython WASI',
        'https://github.com/agebe/ria',
        [
            (_RIA_CTRL_1, 'hello, world!\njava.lang.Object\njava.lang.String\nint\n'),
            (_RIA_CTRL_2, '42\nchar\n'),
            (_RIA_CTRL_3, '18:v2\n'),
        ],
        [
            'val x = 1;\nx = 2;\n',
            'char bad = "ab";\n',
        ],
    ),
    'lethargon82054': (
        'lethargon',
        'Lethargon ARM32 systems language (int/if/else/while/return/pointers/balloc/bload/bstore/putint/putstr) / CPython WASI',
        'https://github.com/gaidardzhiev/lethargon',
        [
            (_LETHARGON_CTRL_1, '3628800\n'),
            (_LETHARGON_CTRL_2, '99:42\n'),
            (_LETHARGON_CTRL_3, '79 75 OK\n'),
        ],
        [
            'int bad(int n) {\n    if (n > 0) { return 1; }\n    int late = 5;\n    return late;\n}\nbad(1);\n',
            'putint(undeclared_var);\n',
        ],
    ),
    'morphyn82054': (
        'morphyn',
        'Morphyn event-driven entity language (entity/has/pool/1-based .at[]/event/->/emit/check) / CPython WASI',
        'https://github.com/jvnkoo/morphyn',
        [
            (_MORPHY_CTRL_1, 'Before: 64 25 12 22 11\nAfter: 11 12 22 25 64\n'),
            (_MORPHY_CTRL_2, 'HP: 60\nHP: -5\nEnemy defeated false\n'),
            (_MORPHY_CTRL_3, 'fib7= 13\n'),
        ],
        [
            'entity Broken {\n  has x: 1\n}\n',
            'entity Bad {\n  event init {\n    emit log(missing_var)\n  }\n}\n',
        ],
    ),
    'gnscript82054': (
        'GNScript',
        'GNScript dynamic OOP language (function/return/void/if/else/for/while/refbox/create/extensions/print/printInline) / CPython WASI',
        'https://github.com/Shimakaze-Kan/GNScript',
        [
            (_GNS_CTRL_1, 'amicable\n'),
            (_GNS_CTRL_2, '0 2 end:20\nABC:3-2-1\n'),
            (_GNS_CTRL_3, 'e=101:1\n'),
        ],
        [
            'refbox const C\n  x = 1\nend\nrefbox C\n  x = 2\nend\n',
            'refbox S\n  guarded g = 9\nend\ns = create S\nprint s.g\n',
        ],
    ),
    'liminal82054': (
        'liminal',
        'Liminal 2D gravity-physics esolang (gravity/walls #/wind >> <</@[r,c]/bottom-up execution/let/print) / CPython WASI',
        'https://github.com/HelgeSverre/liminal',
        [
            (_LIMINAL_CTRL_1, '42\n'),
            (_LIMINAL_CTRL_2, '35\n'),
            (_LIMINAL_CTRL_3, 'AB9e\n'),
        ],
        [
            '>> unmatched wind\n',
            'print unknown_sym\n',
        ],
    ),
    'voila82054': (
        'Voila',
        'Voila semicolon-delimited type-immutable language (True/False/if/elif/else/while/for/def/lists/print) / CPython WASI',
        'https://github.com/EbGazar/Voila',
        [
            (_VOILA_CTRL_1, '120\n'),
            (_VOILA_CTRL_2, 'neg zero pos\n'),
            (_VOILA_CTRL_3, '29 True\n'),
        ],
        [
            'x = 10;\nx = "type_change";\n',
            'print(1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82054a.py', k], tests, ref)
