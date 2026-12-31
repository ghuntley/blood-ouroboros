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


def emit_loxdown(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('loxdown wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'loxdown83051')


def emit_taylor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'taylor83051')


wrap = {
    'loxdown83051': emit_loxdown,
    'taylor83051': emit_taylor,
}


# --- Positive controls & negative checks ---

_LOXDOWN_CTRL_1 = """\
// Classes, union types, and type aliases from spec
class Cat {
    name: String;
    init(name: String) {
        this.name = name;
    }
    sound(): String {
        return this.name + ":Meow";
    }
}

class Dog {
    name: String;
    init(name: String) {
        this.name = name;
    }
    sound(): String {
        return this.name + ":Woof";
    }
}

type Animal = Cat | Dog;

fun makePetSound(pet: Animal) {
    print(pet.sound() + "!");
}

var c: Animal = Cat("Milo");
var d: Animal = Dog("Rex");
makePetSound(c);
makePetSound(d);
"""

_LOXDOWN_CTRL_2 = """\
// Flow-sensitive typing with isInstance and nil-safety
fun double(value: Number | String): Number {
    if (isInstance(value, Number)) {
        return value * 2;
    }
    return Number(value) * 2;
}

fun addOptional(x: Number, y: Number | Nil): Number {
    if (y) return x + y;
    else return x;
}

print double(2);
print double("3");
print addOptional(2, 3);
print addOptional(6, nil);
"""

_LOXDOWN_CTRL_3 = """\
// Generics, type inference, Array[T], and callable types
fun iff[T](condition: Boolean, ifTrue: T, ifFalse: T): T {
    if (condition) {
        return ifTrue;
    } else {
        return ifFalse;
    }
}

type NumberToString = fun (Number): String;

fun fmt(n: Number): String {
    return "#" + String(n);
}

fun applyFmt(fn: NumberToString, v: Number): String {
    return fn(v);
}

var hour = 13;
var rem = iff[Number | Nil](hour >= 9 and hour < 17, 17 - hour, nil);
var greeting = iff(hour >= 12, "Good afternoon", "Good morning");
print greeting;
if (rem != nil) {
    print applyFmt(fmt, rem);
}

var xs: Array[Number] = [1, 2, 3];
xs.append(4);
var sum = 0;
var i = 0;
while (i < xs.length) {
    sum = sum + xs[i];
    i = i + 1;
}
print sum;
"""

_LOXDOWN_CTRL_4 = """\
/* Generic class, recursion, and for-loop */
class Box[T] {
    val: T;
    init(val: T) {
        this.val = val;
    }
    get(): T {
        return this.val;
    }
}

fun fact(n: Number): Number {
    if (n <= 1) return 1;
    return n * fact(n - 1);
}

var b = Box[Number](fact(5));
var acc = 0;
for (var k = 1; k <= 4; k = k + 1) {
    acc = acc + k;
}
print String(b.get()) + ":" + String(acc);
"""

_TAYLOR_CTRL_1 = """\
# Recursive stored function and map over list (from spec)
(def! fib (fn* (n)
  (if (or (eq n 1) (eq n 2))
    1
    (add (_fib (sub n 1)) (_fib (sub n 2))))))

(map _fib (list 5 8 2))
"""

_TAYLOR_CTRL_2 = """\
; Lambdas, stored function, let*, and arithmetic
(def! myfunction (fn* (a b) (add (add (sub a b) a) b)))
(let* (
    x (_myfunction 5 3)
    y ((fn* (a b) (add (mul a b) b)) 2 3)
    z (if (gt 4 9) 100 (add (sub 7 2) 1))
    lst (list x y z (div 84 7))
)
    (nth lst 0)
    (add (add (nth lst 0) (nth lst 1)) (add (nth lst 2) (nth lst 3)))
)
"""

_TAYLOR_CTRL_3 = """\
; Structs, maps, storage slots, and caller (Ballot contract primitives)
(list
    (defstruct! Proposal (list String32 Uint))
    (defmap! "votes" Address Uint)
    (store! 0 (caller))
    (def! p (struct! Proposal (list "alpha" 10)))
    (def! p_types (defstruct Proposal))
    (def! p_refs (refs-struct p))
    (update! (nth p_types 1) (nth p_refs 1) (add (nth (list-struct p) 1) 5))
    (mapset! votes (sload 0 Address) (nth (list-struct (getfrom Proposal 0)) 1))
)
(mapget votes (caller))
"""

_TAYLOR_CTRL_4 = """\
# String and hex byte concatenation/slicing and boolean predicates
(let* (
    h (concat "0x11aaaabb" "0x221111ccdd")
    c (contig 2 "0x221111ccdd")
    ok (and (true? (eq 3 3)) (not (nil? h)))
)
    (concat h ":" c ":" (if ok "yes" "no") "\n")
)
"""


SPECS = {
    'loxdown83051': (
        'loxdown',
        'Loxdown statically-typed Lox variant (type inference/unions/aliases/generics/flow-typing/nil-safety/classes/arrays/print) / CPython WASI',
        'https://github.com/DavidTimms/loxdown',
        [
            (_LOXDOWN_CTRL_1, 'Milo:Meow!\nRex:Woof!\n'),
            (_LOXDOWN_CTRL_2, '4\n6\n5\n6\n'),
            (_LOXDOWN_CTRL_3, 'Good afternoon\n#4\n10\n'),
            (_LOXDOWN_CTRL_4, '120:10\n'),
        ],
        [
            'var x: Number = nil;\nprint x;\n',
            'fun bad(v: Number | String): Number { return v * 2; }\nprint bad(3);\n',
            'fun f(x: Number): String { return x + 1; }\nprint f(2);\n',
            'print 10 / 0;\n',
        ],
    ),
    'taylor83051': (
        'taylor',
        'Taylor Lisp-like functional specification language (fn*/def!/let*, map/list/nth, add/sub/mul/div, concat/contig, structs/maps/storage) / CPython WASI',
        'https://github.com/loredanacirstea/taylor',
        [
            (_TAYLOR_CTRL_1, '(5 21 1)\n'),
            (_TAYLOR_CTRL_2, '37\n'),
            (_TAYLOR_CTRL_3, '15\n'),
            (_TAYLOR_CTRL_4, '0x11aaaabb221111ccdd:0x2211:yes\n'),
        ],
        [
            '(revert "unauthorized")\n',
            '(div 10 0)\n',
            '(add 1 "two")\n',
            '(unknown_fn 1 2)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83051a.py', k], tests, ref)
