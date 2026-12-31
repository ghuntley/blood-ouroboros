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


def _escape_fz_str(s):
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
        elif c == '\0':
            out.append('\\0')
        elif o < 32 or o >= 127:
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


def emit_flowerzzz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_fz_str(left) + D + _escape_fz_str(right) + '");\n'
    return _make_source(raw, prog, 'flowerzzz91022')


wrap = {
    'flowerzzz91022': emit_flowerzzz,
}


_CTRL_1 = """\
/* skeleton, constructors, hermetic/overt members, to_string, free */
overt skeleton Dog {
    hermetic int age;
    overt string name;

    overt Dog(string n) {
        my.name = n;
        my.age = 0;
    }

    overt birthday() : void {
        my.age = my.age + 1;
    }

    overt describe() : string {
        return my.name + " is " + my.age;
    }

    overt to_string() : string {
        return my.name + " (" + to_string(my.age) + ")";
    }
}

exists Dog d = new Dog("Rex");
d.birthday();
d.birthday();
exists string line = d.describe();
println(line);
println(d);
free(line);
free(d);
"""

_CTRL_2 = """\
// arity overloading, exponentiation, bitwise, bit intrinsics, ternary, loops
overt greet() : void { println("hi"); }
overt greet(string who) : void { println("hi " + who); }
overt greet(string who, int n) : void {
    forall i in range(0, n) {
        print(who);
        if (i + 1 < n) { print("-"); }
    }
    println("");
}

overt main() {
    greet();
    greet("fz");
    greet("x", 3);

    exists int a = 12;
    exists int b = 10;
    println(a & b);
    println(a | b);
    println(a ^^ b);
    println(~a);
    println(2 ^ 3 ^ 2);
    println(-2 ^ 2);
    println(b_clz(8));
    println(b_popcount(255));
    println(b_pext(0x0f0f0f0f, 0x0f0f0f0f));
    exists int bits = (a == 0) ? 1 : b_bitwidth(a);
    println(bits);
}
"""

_CTRL_3 = """\
// arrays, maps, bytes, uint64, math, string escapes, defer
overt run_demo() {
    defer { println("deferred-2"); }
    defer { println("deferred-1"); }

    exists uint64[] v = [3, 1, 2];
    v.sort();
    println(v.sum());

    exists map[string, int] tally;
    tally.set("the", 1);
    tally["cat"] = 4;
    println(tally["the"] + tally.get_or("nope", 9));
    println(tally.len);

    exists bytes raw = b"hi\\x41";
    raw.push(0x42);
    println(to_string(b_popcount_bytes(raw)));

    println(round_at(sin(pi() / 2.0), 6));
    println("\\x41\\x42\\x43");
    println(to_string("\\x00\\x00".len));
}

run_demo();
"""

_CTRL_4 = """\
// int64, int128, uint64, shifts, for loop, string conversions
exists int128 m = 1000000000000000000;
println(m * m);

exists uint64 top = 1u64 << 63;
println(top >> 60);
println(to_int64(0xFFFFFFFFFFFFFFFFu64));
println(to_string(to_int128("123456789012345678901234567890")));

exists int acc = 0;
for (exists int i = 1; i <= 5; i++) {
    acc += i * i;
}
println(acc);
"""


SPECS = {
    'flowerzzz91022': (
        'flowerzzz',
        'flowerzzz statically-typed C-targeting language (overt/hermetic, skeleton/my/new/free, arity overloads, int64/int128/uint64/float128, ^, bitwise & b_* intrinsics, ?:, for/forall/defer, \\xNN escapes, print/println) / CPython WASI',
        'https://github.com/neonballs/flowerzzz',
        [
            (_CTRL_1, 'Rex is 2\nRex (2)\n'),
            (_CTRL_2, 'hi\nhi fz\nx-x-x\n8\n14\n6\n-13\n512\n-4\n28\n8\n65535\n4\n'),
            (_CTRL_3, '6\n10\n2\n11\n1\nABC\n2\ndeferred-1\ndeferred-2\n'),
            (_CTRL_4, '1000000000000000000000000000000000000\n8\n-1\n123456789012345678901234567890\n55\n'),
        ],
        [
            'exists int x = 5;\nexists int y = (x) ? 1 : 2;\n',
            'exists int64 a = 1; exists uint64 b = 2u64; println(a + b);\n',
            'println("\\xZZ");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91022a.py', k], tests, ref)
