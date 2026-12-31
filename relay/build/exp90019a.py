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


def _escape_lasca_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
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


def emit_lasca(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lasca-compiler wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'def main() = println("' + _escape_lasca_double(left) + D + _escape_lasca_double(right) + '")\n'
    return _make_source(raw, prog, 'lasca90019')


wrap = {
    'lasca90019': emit_lasca,
}


_LASCA_CTRL_1 = """\
-- Algebraic data type a la Haskell (from Lasca README)
data JValue
    = JNull
    | JNum(n: Float)
    | JString(s: String)
    | JBool(v: Bool)
    | JArray(v: [JValue])
    | JObject(v: Map String JValue)

def jsonToString(js: JValue) = match js {
    JObject(m) ->
        if Map.isEmpty(m) then "{}" else {
            res = Array.makeArray(m.size, "");
            var idx = 0;
            Map.foreachWithKey(m, { k, v ->
                setIndex(res, idx.readVar, "\\"${k}\\": ${jsonToString(v)}");
                idx := idx.readVar + 1;
            });
            s = String.join(", ", res);
            "{ ${s} }"
        }
    JNull -> "null"
    JNum(n) -> toString(n)
    JBool(v) -> toString(v)
    JString(v) -> "\\"${v}\\""
    JArray(v) -> {
        values = Array.map(v, jsonToString);
        toString(values);
    }
}

def main() = {
    m0 = Map.empty();
    m1 = Map.put(m0, "ok", JBool(true));
    m2 = Map.put(m1, "items", JArray([JNum(1), JString("hi"), JNull]));
    println(jsonToString(JObject(m2)));
    println(jsonToString(JObject(Map.empty())));
}
"""

_LASCA_CTRL_2 = """\
-- Out-of-order function definitions, recursion, and UFCS
def main() = {
    println("Hello Lasca!");
    println("fib=" + toString(fib(8)));
    println("ufcs=" + toString(10.plus(25)) + "," + "ok".toString);
}

def fib(n: Int) = if n < 2 then n else fib(n - 1) + fib(n - 2)

def plus(l: Int, r: Int) = l + r
"""

_LASCA_CTRL_3 = """\
-- Inner functions, mutable Var cells, lambdas, and Option/Either ADTs
def evalOpt(x: Option Int) = match x {
    Some(v) -> v * 2
    None -> -1
}

def evalEither(e: Either String Int) = match e {
    Left(msg) -> "err:" + msg
    Right(n) -> "val:" + toString(n)
}

def main() = {
    def step(acc, item) = acc + item;
    var total = 0;
    Array.map([3, 5, 7], { v -> total := step(total.readVar, v) });
    println("sum=${total.readVar}");
    println("opt=${evalOpt(Some(9))},${evalOpt(None)}");
    println(evalEither(Left("bad")) + ";" + evalEither(Right(42)));
}
"""

_LASCA_CTRL_4 = """\
-- Boolean logic, arithmetic precedence, string interpolation, and multiline strings
def classify(n: Int) =
    if n > 0 && !(n == 5) then "pos"
    else if n == 5 || n == 0 then "special"
    else "neg"

def main() = {
    a = (2 + 3) * 4 - 9 / 2;
    println("a = ${a}");
    println("${classify(7)}:${classify(5)}:${classify(-2)}");
    msg = "line1
line2";
    println(msg);
}
"""


SPECS = {
    'lasca90019': (
        'lasca-compiler',
        'Lasca functional language (data ADTs, out-of-order and inner def functions, match pattern matching, if/then/else, var/readVar/:=, closures, UFCS, string interpolation, println) / CPython WASI',
        'https://github.com/nau/lasca-compiler',
        [
            (_LASCA_CTRL_1, '{ "ok": true, "items": [1, "hi", null] }\n{}\n'),
            (_LASCA_CTRL_2, 'Hello Lasca!\nfib=21\nufcs=35,ok\n'),
            (_LASCA_CTRL_3, 'sum=15\nopt=18,-1\nerr:bad;val:42\n'),
            (_LASCA_CTRL_4, 'a = 16\npos:special:neg\nline1\nline2\n'),
        ],
        [
            'def main() = println(missing_var)\n',
            'def main() = println("unterminated)\n',
            'def main() = { x = 1; x := 2; println(x) }\n',
            'data Color = Red | Blue\ndef main() = println(match Red { Blue -> "b" })\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90019a.py', k], tests, ref)
