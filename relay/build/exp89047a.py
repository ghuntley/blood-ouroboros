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


def emit_lumpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'lumpy89047')


wrap = {
    'lumpy89047': emit_lumpy,
}


_LUMPY_CTRL_1 = """\
# examples/hello-world.lumpy

println("Hello, world!");
"""

_LUMPY_CTRL_2 = """\
# examples/value-semantics-and-structural-equality.lumpy

let x = ["foo", {"bar": 123}, "baz"];
let y = x; # x is assigned to y by copy
println(`x is ` + repr(x));
println(`y is ` + repr(y));
# x and y are separate values that are structurally equal
println(`x == y is ` + repr(x == y));

print("\\n");

# updates to x and y do not affect each other, because they are separate values
x[0] = "abc";
y[1]["bar"] = "xyz";
println(`x is ` + repr(x));
println(`y is ` + repr(y));
# x and y are no longer structurally equal as their contents' now differ
println(`x == y is ` + repr(x == y));

print("\\n");

let z = ["foo", {"bar": "xyz"}, "baz"];
println(`z is ` + repr(z));
# y and z are separate values with structural equality
println(`y == z is ` + repr(y == z));
"""

_LUMPY_CTRL_3 = """\
# examples/metamap.lumpy

let vec2 = {
    "type": "vec2",
    "init": function(x, y) {
        return new vec2 {
            "x": x,
            "y": y,
        };
    },
    "magnitude": function(self) {
        return math::sqrt(self.*.x * self.*.x + self.*.y * self.*.y);
    },
    "normalized": function(self) {
        let magnitude = vec2::magnitude(self);
        return vec2::init(self.*.x / magnitude, self.*.y / magnitude);
    },
};

let v = vec2::init(3, 4);
println(`v is ` + repr(v) + ` of type ` + type(v));
println(`v.magnitude() is ` + repr(v.magnitude()));
println(`v.normalized() is ` + repr(v.normalized()));
"""

_LUMPY_CTRL_4 = """\
# examples/pass-by-value-and-pass-by-reference.lumpy

let f = function(person) {
    println("[within function f] person is " + repr(person));
    person["favorite color"] = "purple";
    println("[within function f] person after modification is " + repr(person));
};

let alice = {"name": "alice", "age": 32};
println("alice before calling f is " + repr(alice));
f(alice); # pass a copy of alice
println("alice after calling f is still " + repr(alice));

print("\\n");

let birthday = function(person_ref) {
    # dereference `person_ref` and add one to their `"age"` field.
    person_ref.*.age = person_ref.*.age + 1;
};

birthday(alice.&); # pass a reference to alice
println("alice after calling birthday is " + repr(alice));

print("\\n");

let meta = {
    "birthday": function(self) {
        self.*.age = self.*["age"] + 1;
    },
};
setmeta(alice.&, meta);
alice.birthday(); # alice.& is implicitly passed as the first argument
println("alice after calling birthday (again) is " + repr(alice));
"""


_LUMPY_OUT_2 = """\
x is ["foo", {"bar": 123}, "baz"]
y is ["foo", {"bar": 123}, "baz"]
x == y is true

x is ["abc", {"bar": 123}, "baz"]
y is ["foo", {"bar": "xyz"}, "baz"]
x == y is false

z is ["foo", {"bar": "xyz"}, "baz"]
y == z is true
"""

_LUMPY_OUT_3 = """\
v is {"x": 3, "y": 4} of type vec2
v.magnitude() is 5
v.normalized() is {"x": 0.6, "y": 0.8}
"""

_LUMPY_OUT_4 = """\
alice before calling f is {"name": "alice", "age": 32}
[within function f] person is {"name": "alice", "age": 32}
[within function f] person after modification is {"name": "alice", "age": 32, "favorite color": "purple"}
alice after calling f is still {"name": "alice", "age": 32}

alice after calling birthday is {"name": "alice", "age": 33}

alice after calling birthday (again) is {"name": "alice", "age": 34}
"""


SPECS = {
    'lumpy89047': (
        'lumpy',
        'Lumpy value-semantics scripting language (copy-on-assign/pass, structural ==, .&/.* references, new/setmeta/type metamaps, :: namespaces, math::sqrt, repr, print/println) / CPython WASI',
        'https://github.com/ashn-dot-dev/lumpy',
        [
            (_LUMPY_CTRL_1, 'Hello, world!\n'),
            (_LUMPY_CTRL_2, _LUMPY_OUT_2),
            (_LUMPY_CTRL_3, _LUMPY_OUT_3),
            (_LUMPY_CTRL_4, _LUMPY_OUT_4),
        ],
        [
            'println(missing_var);\n',
            'let x = 1 / 0;\nprintln(repr(x));\n',
            'let a = {"x": 1};\na.missing_method();\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89047a.py', k], tests, ref)
