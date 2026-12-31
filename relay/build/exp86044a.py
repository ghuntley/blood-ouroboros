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


def _escape_intro_str(s):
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


def _emit_intro_str_calls(s):
    if not s:
        return ''
    pieces = s.split('${')
    calls = []
    for idx, piece in enumerate(pieces):
        if idx > 0:
            piece = '{' + piece
        if idx + 1 < len(pieces):
            piece = piece + '$'
        calls.append('::sio::print("' + _escape_intro_str(piece) + '");')
    return ''.join(calls)


def emit_intro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        _emit_intro_str_calls(left)
        + '::sio::print("' + D + '");'
        + _emit_intro_str_calls(right)
        + '\n'
    )
    return _make_source(raw, prog, 'intro86044')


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


wrap = {
    'intro86044': emit_intro,
}


# --- Positive controls & negative checks ---

_INTRO_CTRL_1 = """\
# Generators, comprehensions, records, and string interpolation
import ::sio;

var triple(x, y, z) -> return [a <- x; b <- y; c <- z;]; end;
var cond(a, b, c) -> return a * a + b * b == c * c; end;
var tris <- {triple(a, b, c) | a from 1 to 10 && b from a to 10 && c from b to 10 ?? cond(a, b, c)};

var length(s) ->
    var retval <- 0;
    for i in s do
        retval <- retval + 1;
    done;
    return retval;
end;

var count <- length(tris);
var slen <- length("Intro");
print("${count}:${slen}:${tris}\\n");
"""

_INTRO_CTRL_2 = """\
/* Variants, case matching, dictionaries, and backslash key removal */
var classify(v) ->
    case v of
        A x then return x;
      | B a b then return a + b;
    end;
end;

var d <- {"a" => 1, "b" => 2, "c" => 3};
d \\ "b";
var out <- 0;
case d["b"] of
    None then out <- classify([:A x <- 10;]);
  | Some value then out <- value;
end;
case d["c"] of
    None then
  | Some value then out <- out + classify([:B a <- value; b <- 29;]);
end;
::sio::print("out=${out}\\n");
"""

_INTRO_CTRL_3 = """\
# Higher-order closures, polymorphic recursion, and yield generators
var line(slope, offset) ->
    return fun(x) -> return slope * x + offset; end;
end;

var fib(n) ->
    if n <= 2 then
        return 1;
    else
        return fib(n - 1) + fib(n - 2);
    end;
end;

var append(s1, s2) ->
    for x in s1 do yield x; done;
    for x in s2 do yield x; done;
    yield done;
end;

var l1 <- line(2, 3);
var l2 <- line(1.5, 2.0);
var v1 <- l1(4);
var v2 <- l2(2.0);
var f7 <- fib(7);
var seq <- {x | x in append({10, 20}, {30, 40})};
var tail <- seq[1:last];
::sio::print("${v1};${v2};${f7};${tail}\\n");
"""

_INTRO_CTRL_4 = """\
# Modules with exports, opaque types, constructors, and while loops
module ::Pair exports
    type Pair(?a, ?b);
    first:(Pair(?a, ?b)) -> ?a;
    second:(Pair(?a, ?b)) -> ?b;
    swap:(Pair(?a, ?b)) -> Pair(?b, ?a);
from
    var Pair(a, b) -> return [first <- a; second <- b;]; end;
    var first(a) -> return a.first; end;
    var second(a) -> return a.second; end;
    var swap(a) -> return [first <- a.second; second <- a.first;]; end;
end.

import ::Pair;
var p <- Pair(6, "six");
var q <- swap(p);
var i <- 1;
var sum <- 0;
while i <= first(p) do
    sum <- sum + i;
    i <- i + 1;
done;
var q1 <- first(q);
var q2 <- second(q);
::sio::print("${q1}-${q2}:${sum}\\n");
"""


SPECS = {
    'intro86044': (
        'Intro',
        'Hindley-Milner statically-typed functional/imperative language (var/fun/yield/records/variants/case/dicts/generators/modules/::sio::print) / CPython WASI',
        'https://github.com/orycho/Intro',
        [
            (_INTRO_CTRL_1, '2:5:{[ a<-3; b<-4; c<-5; ], [ a<-6; b<-8; c<-10; ]}\n'),
            (_INTRO_CTRL_2, 'out=42\n'),
            (_INTRO_CTRL_3, '11;5.000000;13;{20, 30, 40}\n'),
            (_INTRO_CTRL_4, 'six-6:21\n'),
        ],
        [
            'var line(s, o) -> return fun(x) -> return s * x + o; end; end; var l <- line(1.2, 2.3); l(1);\n',
            'var line(s, o) -> return fun(x) -> return s * x + o; end; end; var l1 <- line(2, 3); var l2 <- line(1.2, 2.3); l1 <- l2;\n',
            'var xs <- {1, "two"};\n',
            'var f(a) -> case a of A x then return x; | B y then return y; end; end; f([:C z <- 1;]);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86044a.py', k], tests, ref)
