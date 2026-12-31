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


def _escape_satie_dq(s):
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
        elif c == '$':
            out.append('\\$')
        elif o < 32 or o == 127:
            out.append('\\u%04x' % o)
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


def _encode_satie_str_expr(s):
    if not s:
        return ''
    # Use documented double-quoted string with escapes and r"$" for verbatim '$'
    parts = s.split('$')
    exprs = []
    for idx, part in enumerate(parts):
        if part:
            exprs.append('"' + _escape_satie_dq(part) + '"')
        if idx + 1 < len(parts):
            exprs.append('r"$"')
    return ' ~ '.join(exprs)


def emit_satie(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Satie wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    chunks = []
    le = _encode_satie_str_expr(left)
    if le:
        chunks.append(le)
    chunks.append('r"' + D + '"')
    re_ = _encode_satie_str_expr(right)
    if re_:
        chunks.append(re_)
    expr = ' ~ '.join(chunks)
    prog = (
        'import Std.stdio: writeln\n\n'
        'export fn main(args) {\n'
        '    writeln(' + expr + ')\n'
        '}\n'
    )
    return _make_source(raw, prog, 'satie92001')


wrap = {
    'satie92001': emit_satie,
}


_SATIE_CTRL_1 = """\
import Std.tasks: Task
import Std.lists
import Std.stdio: writeln

export fn main(args) {
    ?tasks := startTributes(4, 0, []),
    lists.foreach(fn (t) {
        t~>hail("Standing on the shoulders of ${tasks.length} giants")
    }, tasks)
}

fn startTributes(numberOfTributes, n, tasks) {
    if n < numberOfTributes {
        ?t := launch Tribute(n: n),
        startTributes(numberOfTributes, n + 1, t @ tasks)
    } else {
        tasks
    }
}

task Tribute {
    public n: Int
    public fn hail(message: String) {
        writeln("$n: $message"),
        this(stopTask: true)
    }
}
"""

_SATIE_CTRL_2 = """\
import Std.stdio: writeln

#Either($t1, $t2) = #This($t1) or #That($t2)

enum Color {
    red
    green
    blue
}

record ColorIterator implements Iterator<Color> {
    private colors

    public fn next() {
        if !hasNext() {
            #This(false)
        } else {
            #That((this(colors: colors.rest()), colors.first()))
        }
    }

    public fn hasNext() {
        !colors.isEmpty()
    }
}

export fn main() {
    ?colors := [Color%red, Color%blue, Color%green],
    ?iterator := ColorIterator(colors: colors),
    ?iterate := fn (it) {
        switch it.next() {
            case #That((?next_it, ?col)) {
                writeln("Color: ${col.name} (${col.value})"),
                self(next_it)
            }
            case #This(_) {
                true
            }
        }
    },
    iterate(iterator)
}
"""

_SATIE_CTRL_3 = """\
import Std.stdio: writeln
import Std.lists

fn calc(a, b, c = 10) {
    a * b + c
}

fn calc(x) {
    x + 1
}

export fn main(args) {
    ?xs := [10, 20, 30, 40, 50],
    ?sl := xs[1 .. 3],
    ?tail := xs[2 .. $ - 1],
    ?up := sl[1 = 99],
    ?prep := 5 ~ up,
    ?mp := ["a": 1, "b": 2],
    ?mp2 := mp["b": 7, "c": 9].delete("a"),
    ?tup := <100, <42, [7, 8]>>,
    <_, <?v, [_, ?w]>> := tup,
    ?sorted := lists.sort([3, 1, 4, 2], fn (x, y) { x lt y }),
    writeln("${calc(2, 3)}|${calc(a: 2, b: 3, c: 1)}|${calc(5)}"),
    writeln("${sl.toString()}|${tail.toString()}|${prep.toString()}"),
    writeln("${mp2["b"]}|${mp2["c"]}|${mp2.length}"),
    writeln("$v|$w|${sorted.toString()}")
}
"""

_SATIE_CTRL_4 = """\
import Std.stdio: writeln

export fn main() {
    // Numeric formats, casts, shifts, raw strings, and block scopes
    ?dec := 15,
    ?oct := 017,
    ?hex := 0xff,
    ?bin := 0b1010,
    ?flt := .5e2,
    ?sum_i := dec + oct + (hex bsr 4) + (bin bsl 1) + cast(int)flt,
    ?shadow := {
        ?dec := 100,
        dec + 23
    },
    ?raw := r"foo\\nbar",
    ?ch := 'A',
    ?msg := "ok:" ~ ch,
    ?cmp := (dec == oct) && (bin lt hex) && (flt gte 50.0),
    writeln("${sum_i}|${shadow}|${dec}|${raw.length}|$msg|$cmp|${raw.isString()}|${ch.isChar()}")
}
"""


SPECS = {
    'satie92001': (
        'satie',
        'Satie concurrent functional scripting language (pattern matching, Hindley-Milner style, tuples/lists/maps, enums/records/tasks, raw & interpolated strings, Std.stdio: writeln) / CPython WASI',
        'https://github.com/joagre/satie',
        [
            (
                _SATIE_CTRL_1,
                '3: Standing on the shoulders of 4 giants\n'
                '2: Standing on the shoulders of 4 giants\n'
                '1: Standing on the shoulders of 4 giants\n'
                '0: Standing on the shoulders of 4 giants\n',
            ),
            (
                _SATIE_CTRL_2,
                'Color: red (0)\n'
                'Color: blue (2)\n'
                'Color: green (1)\n',
            ),
            (
                _SATIE_CTRL_3,
                '16|7|6\n'
                '[20, 30, 40]|[30, 40, 50]|[5, 20, 99, 40]\n'
                '7|9|2\n'
                '42|8|[1, 2, 3, 4]\n',
            ),
            (
                _SATIE_CTRL_4,
                '115|123|15|8|ok:A|true|true|true\n',
            ),
        ],
        [
            'import Std.stdio: writeln\nexport fn main() { ?a := 3, ?b := 3.0, writeln(a + b) }\n',
            'import Std.stdio: writeln\nexport fn main() { ?a := 42, a = "foo", writeln(a) }\n',
            'import Std.stdio: writeln\nexport fn main() { writeln(missing_var) }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92001a.py', k], tests, ref)
