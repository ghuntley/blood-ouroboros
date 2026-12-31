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


def emit_isay(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'std.out("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'isay90017')


def emit_weel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('weel wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'weel90017')


wrap = {
    'isay90017': emit_isay,
    'weel90017': emit_weel,
}


_ISAY_CTRL_1 = """\
array.range(1, 10)
    .array.filter((n) => n % 2 == 1)
    .array.map((n) => n * n)
    .array.reduce((acc, x) => acc + x, 0)
    .std.outln()
"""

_ISAY_CTRL_2 = """\
std.in("./res/a.txt\\n./tmp/b.txt\\n./src/main.js\\n./src/util.js")
    .string.split({method: "newline"})
    .array.filter(is.startsWith(["./res", "./src"]))
    .array.sort()
    .json.stringify({compact: true})
    .std.outln()
"""

_ISAY_CTRL_3 = """\
json.parse('[{"name":"zeta","v":2},{"name":"alpha","v":15},{"name":"beta","v":8}]')
    .array.filter((row) => row.v >= 5)
    .array.sort("name")
    .array.map((row) => row.name + ":" + row.v)
    .string.format("{0}|{1}")
    .std.outln()
"""

_ISAY_CTRL_4 = """\
math.divmod(29, 6)
    .math.add(1)
    .step.if((pair) => pair[0] == 5)
    .step.then((pair) => "q=" + pair[0] + ",r=" + pair[1])
    .step.else("other")
    .std.outln()
"""

_WEEL_CTRL_1 = """\
ms = {};

func ms:fold(fc)
    assert(isMap(this), "Value is not a map");
    if size(this) == 0 then
        return null;
    elseif size(this) == 1 then
        return this[0];
    else
        ret = fc(this[0], this[1]);
        for i = 2, size(this) - 1 do
            ret = fc(ret, this[i]);
        end
        return ret;
    end
end

func ms:populate(sz, fc)
    assert(sz > 0, "Size is zero or less");
    assert(isMap(this), "Value is not a map");
    assert(funcCheck(fc, 1, true) || funcCheck(fc, 2, true),
        "Illegal populator function signature");
    if funcArgs(fc) == 2 then
        for i = 0, sz - 1 do
            this[] = fc(this, i);
        end
    else
        for i = 0, sz - 1 do
            this[] = fc(i);
        end
    end
    return this;
end

func ms:filter(fc)
    assert(funcCheck(fc, 1, true), "Illegal filter function.");
    assert(isMap(this), "Value is not a map");
    ret = {};
    foreach v in this do
        if fc(v) then
            ret[] = v;
        end
    end
    return ret;
end

funcReg("map", ms);

println(
    {}
        ::populate(9, @{(i) return i + 1})
        ::filter(
            @{ (v)
                return (v % 3) && (v % 5) ? false : true;
             })
        ::fold(
            @{ (a, b)
                return a + b;
             })
);
"""

_WEEL_CTRL_2 = """\
FUNC fib(n)
    IF n < 2 THEN
        RETURN n;
    ELSE
        RETURN fib(n - 1) + fib(n - 2);
    END
END

FUNC main()
    total = 0;
    FOR i = 1, 7 DO
        total = total + fib(i);
    END
    PRINTLN("sum=" + total);
END
"""

_WEEL_CTRL_3 = """\
acc = {};
for k = 1, 6 do
    if k == 3 then
        continue;
    elseif k == 6 then
        break;
    end
    acc[] = k * 10;
end
foreach item in acc do
    println(item);
end
"""

_WEEL_CTRL_4 = """\
box = { label: "ok", count: 4 };
func box:bump(delta)
    this.count = this.count + delta;
    return this;
end
box->bump(3);
println(box.label + ":" + box.count);
"""


SPECS = {
    'isay90017': (
        'isay',
        'I Say chain-piped functional scripting language (<domain>.<fn> pipe chains, single top-level chain, std/array/string/math/is/not/step/loop/json/object domains, lambdas) / CPython WASI',
        'https://github.com/celsasser/isay',
        [
            (_ISAY_CTRL_1, '165\n'),
            (_ISAY_CTRL_2, '["./res/a.txt","./src/main.js","./src/util.js"]\n'),
            (_ISAY_CTRL_3, 'alpha:15|beta:8\n'),
            (_ISAY_CTRL_4, 'q=5,r=6\n'),
        ],
        [
            'std.outln("one")\nstd.outln("two")\n',
            'unknownDomain.fn(1).std.outln()\n',
            'math.add(1, 2).debug.assert((x) => x > 10).std.outln()\n',
        ],
    ),
    'weel90017': (
        'weel',
        'Weel dynamically-typed case-insensitive scripting language (func/sub, :: cascading type-bound methods, -> OOP calls, @{} lambdas, {} maps, for/foreach/if/elseif/else, println) / CPython WASI',
        'https://github.com/rjeschke/weel',
        [
            (_WEEL_CTRL_1, '23\n'),
            (_WEEL_CTRL_2, 'sum=33\n'),
            (_WEEL_CTRL_3, '10\n20\n40\n50\n'),
            (_WEEL_CTRL_4, 'ok:7\n'),
        ],
        [
            'assert(false, "boom");\nprintln("unreachable");\n',
            'println(missing_var);\n',
            'if true then println("unclosed");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90017a.py', k], tests, ref)
