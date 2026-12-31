"""Wave 860 Lane 59 build module (JaviScript, Cinnamon)."""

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


def emit_javiscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'javiscript86059')


def emit_cinnamon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'function main\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        'end\n'
    )
    return _make_source(raw, prog, 'cinnamon86059')


wrap = {
    'javiscript86059': emit_javiscript,
    'cinnamon86059': emit_cinnamon,
}


# --- Positive controls & negative checks ---

_JAVI_CTRL_1 = """\
# Variables, types, and print/printl
var a 10
var b 2.5f
var c "ok"
var d true
var e null
var f Undefined
print(a.getType())
print(",")
print(b.getType())
print(",")
print(c.getType())
print(",")
print(d.getType())
print(",")
print(e.getType())
print(",")
printl(f.getType())
"""

_JAVI_CTRL_2 = """\
# Conditionals and WHILE loop
var i 1
var sum 0
WHILE i <= 5
    If i == 3
        print("mid:")
    ElseIf i == 5
        print("end:")
    Else
        print("x:")
    EndIf
    sum = sum + i
    i = i + 1
ENDWHILE
printl(sum)
"""

_JAVI_CTRL_3 = """\
# Custom function with recursion + exit(0)
Func fact(n)
    If n <= 1
        return 1
    EndIf
    return n * fact(n - 1)
EndFunc

printl(fact(6))
exit(0)
printl("unreachable")
"""

_JAVI_CTRL_4 = """\
# Convert and Internal libraries
import Convert
import Internal

var s "42"
var n int(s)
print(tryInt(s))
print(",")
print(tryInt("nope"))
print(",")
print(n + 8)
print(",")
print(getType(float("3.5")))
print(",")
execute("printl(123)")
"""

_CINN_CTRL_1 = """\
// Hello World, named returns, tuples, and bitwise precedence
function divide(a:Int, b:Int) -> q:Int, r:Int
    return a div b, a mod b
end

function main
    var res := divide(17, 5)
    var q, r := divide(17, 5)
    var a, b := 7, 2
    a, b := b, a
    var flags := 6
    var mask := 1
    var ok := flags bitand mask == 0
    println(res.q, ":", res.r, "|", q, ",", r, "|", a, ",", b, "|", ok)
end
"""

_CINN_CTRL_2 = """\
// Ranges and between iterations + line continuations
function main
    for var i in [1..4]
        print(i, " ")
    end
    println("")
    for var i in (0..2..10)
        print(i)
    between
        print(", ")
    end
    println("")
    var x := 1 + ...
        2 + 3
    println(x)
end
"""

_CINN_CTRL_3 = """\
// Switch with implicit break and explicit fall, plus keyword args
function tag(val:Int, prefix := "[", suffix := "]")
    print(prefix, val, suffix)
end

function main
    for var p in [1..4]
        switch p
            case 1, 2
                print("A")
            case 3
                print("B")
                fall
            case default
                print("D")
        end
        print(";")
    end
    tag(9, suffix := "!")
    println("")
end
"""

_CINN_CTRL_4 = """\
// Classes, inheritance, init block, private/protected members, subscript method
class Vessel
    const id := 0
    var shield := 0
    (var) secret := ""
    [var] pilot := ""

    ctor(id:Int, shield:Int, secret:String, pilot:String)
        init
            self.id := id
            self.shield := shield
            self.secret := secret
            self.pilot := pilot
        end
    end

    (method) reveal()
        return self.secret
    end

    method init_secret(s:String)
        self.secret := s
    end

    method status()
        return self.reveal()
    end
end

class Cruiser inherits Vessel
    ctor(id:Int, shield:Int, secret:String, pilot:String)
        init
            self.id := id
            self.shield := shield
            self.pilot := pilot
        end
        self.init_secret(secret)
    end

    method crew()
        return self.pilot
    end

    method[a:Int, b:Int]
        return a * 10 + b
    end
end

function main
    var v := Vessel(1, 50, "omega", "Ace")
    var c := Cruiser(7, 100, "alpha", "Nova")
    println(v.status(), "|", c.id, ":", c.shield, ":", c.status(), ":", c.crew(), ":", c[4, 2])
end
"""


SPECS = {
    'javiscript86059': (
        'JaviScript',
        'JaviScript line-oriented interpreted language (# comments, var, Func/return/EndFunc, If/ElseIf/Else/EndIf, WHILE/ENDWHILE, import Main/Console/Convert/Internal, print/printl/exit) / CPython WASI',
        'https://github.com/Javialonqv/JaviScript',
        [
            (_JAVI_CTRL_1, 'int,float,string,bool,null,undefined\n'),
            (_JAVI_CTRL_2, 'x:x:mid:x:end:15\n'),
            (_JAVI_CTRL_3, '720\n'),
            (_JAVI_CTRL_4, 'true,false,50,float,123\n'),
        ],
        [
            'var x 1\nvar x 2\nprintl(x)\n',
            'printl(int("42"))\n',
            'If true\nprintl("unclosed")\n',
        ],
    ),
    'cinnamon86059': (
        'Cinnamon',
        'Cinnamon C++-wrapping language (function/end, := binding, const, tuples, named returns, div/mod/bitand, [a..step..b) ranges with between, switch/case/fall, class/ctor/method/dtor, print/println) / CPython WASI',
        'https://gitlab.com/mqnc/cinnamon',
        [
            (_CINN_CTRL_1, '3:2|3,2|2,7|true\n'),
            (_CINN_CTRL_2, '1 2 3 4 \n2, 4, 6, 8\n6\n'),
            (_CINN_CTRL_3, 'A;A;BD;D;[9!\n'),
            (_CINN_CTRL_4, 'omega|7:100:alpha:Nova:42\n'),
        ],
        [
            'function main\n    var x = 1\n    println(x)\nend\n',
            'function helper\n    println("no main")\nend\n',
            'function main\n    const c := 5\n    c := 6\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86059a.py', k], tests, ref)
