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


def _escape_tinox(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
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
        elif c == '$' and i + 1 < n and s[i + 1] == '{':
            out.append('$" + "{')
            i += 2
            continue
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
        i += 1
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


def emit_tinox(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'class Main {\n'
        '    fnc main() -> Int32 {\n'
        '        print("' + _escape_tinox(left) + D + _escape_tinox(right) + '")\n'
        '        return 0\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'tinox91052')


wrap = {
    'tinox91052': emit_tinox,
}


_TINOX_CTRL_1 = """\
// Namespace static calls, interpolation, ranges, and loops
namespace math {
    class Utils {
        fnc add(a: Int64, b: Int64) -> Int64 {
            return a + b
        }

        fnc square(x: Int64) -> Int64 {
            return x * x
        }
    }
}

class Main {
    fnc main() -> Int32 {
        const sum = Utils::add(3, 4)
        const sq = Utils::square(5)
        println("sum=${sum},sq=${sq}")
        for i in 0..4 {
            print(i)
        }
        print(":")
        for ch in "ab" {
            print(ch)
        }
        println("")
        return 0
    }
}
"""

_TINOX_CTRL_2 = """\
// Classes, inheritance, constructors, interfaces, tuples, and lambdas
interface Printable {
    fn toString() -> String
}

class Point implements Printable {
    x: Int64
    y: Int64

    fnc new(x: Int64, y: Int64) -> Point {
        return Point { x: x, y: y }
    }

    fn toString() -> String {
        return "(${this.x},${this.y})"
    }
}

class Main {
    fnc apply(x: Int64, f: fnc(Int64) -> Int64) -> Int64 {
        return f(x)
    }

    fnc main() -> Int32 {
        const p = Point::new(3, 4)
        const pair = ((1, 2), 9)
        const doubled = Main::apply(21, n => n * 2)
        println(p.toString() + "|${pair.0.1}|${doubled}")
        return 0
    }
}
"""

_TINOX_CTRL_3 = """\
// Enums, match, arrays, maps, string builtins
enum Direction {
    North
    East
    South
    West
}

class Main {
    fnc turn(d: Direction) -> Direction {
        match d {
            North => return East
            East  => return South
            South => return West
            West  => return North
        }
    }

    fnc main() -> Int32 {
        const next = Main::turn(North)
        const arr = [1, 2]
        arr.push(3)
        const m = @{"one" => 1, "two" => 2}
        m.insert("three", 3)
        const s = "a,b,c".split(",").join("-")
        println("${next}|${arr.len()}|${m.get(\\"three\\")}|" + s.toUpper())
        return 0
    }
}
"""

_TINOX_CTRL_4 = """\
// Defer LIFO order and try/catch/finally/throw
class Main {
    fnc runDefers() -> String {
        defer { print("3") }
        defer { print("2") }
        defer { print("1") }
        return "ok"
    }

    fnc divide(a: Int64, b: Int64) -> Int64 {
        if b == 0 {
            throw "div0"
        }
        return a / b
    }

    fnc main() -> Int32 {
        const r = Main::runDefers()
        print(":" + r + ":")
        try {
            println(Main::divide(10, 0))
        } catch e: RuntimeError {
            print("caught:${e}")
        } finally {
            println(":done")
        }
        return 0
    }
}
"""


SPECS = {
    'tinox91052': (
        'tinox',
        'Statically typed class/namespace language (fnc/fn, :: vs ., enum/match, closures, arrays/maps, defer/try-catch, print/println) / CPython WASI',
        'https://github.com/subnix-work/tinox',
        [
            (_TINOX_CTRL_1, 'sum=7,sq=25\n0123:ab\n'),
            (_TINOX_CTRL_2, '(3,4)|2|42\n'),
            (_TINOX_CTRL_3, 'East|3|3|A-B-C\n'),
            (_TINOX_CTRL_4, '123:ok:caught:div0:done\n'),
        ],
        [
            # Calling static fnc with '.' instead of '::'
            'class Utils { fnc add(a: Int64, b: Int64) -> Int64 { return a + b } }\nclass Main { fnc main() -> Int32 { println(Utils.add(1, 2))\nreturn 0 } }\n',
            # Reassigning const variable
            'class Main { fnc main() -> Int32 { const x = 1\nx = 2\nreturn 0 } }\n',
            # Missing class Main
            'const x = 1\nprintln(x)\n',
            # Division by zero
            'class Main { fnc main() -> Int32 { println(10 / 0)\nreturn 0 } }\n',
            # Unterminated string literal
            'class Main { fnc main() -> Int32 { println("unterminated)\nreturn 0 } }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91052a.py', k], tests, ref)
