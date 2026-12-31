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


def _escape_ao_single(s):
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


def emit_ao(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ao wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "(print '" + _escape_ao_single(left) + D + _escape_ao_single(right) + "')\n"
    return _make_source(raw, prog, 'ao87056')


def emit_fenlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('fenlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'pack main\n'
        'import ("fmt")\n'
        'main <~ () -> () {\n'
        '    ("' + _escape_c_double(left) + D + _escape_c_double(right) + '") |> fmt.Println\n'
        '}\n'
    )
    return _make_source(raw, prog, 'fenlang87056')


wrap = {
    'ao87056': emit_ao,
    'fenlang87056': emit_fenlang,
}


# --- Positive controls & negative checks ---

_AO_CTRL_1 = """\
; Function definition, string concatenation, and arithmetic
((defun foo (a b)
    (print (~ a ' ' b)))
 (foo 123 '456')
 (print (* 2 3 4)))
"""

_AO_CTRL_2 = """\
; Conditionals, equality, negative numbers, and multi-statement blocks
((defun cube (x)
    (* x x x))
 (if (== (cube -3) -27)
    ((print (cube -3))
     (print 'Correct! :)'))
    ((print (cube -3))
     (print 'Incorrect :('))))
"""

_AO_CTRL_3 = """\
; Range iteration with for-each and constants
((= base 10)
 (defun cube (x)
    (* x x x))
 (defun print-cube (x)
    (print (+ base (cube x))))
 (for-each (range -2 2) print-cube))
"""

_AO_CTRL_4 = """\
; Recursive countdown and JSON-array AST evaluation
((defun rec-fn (txt count)
    (if (== count 4)
        (print 'done')
        ((print (~ txt ' ' count))
         (rec-fn (~ count ' + ' 1 ' =') (+ count 1)))))
 (rec-fn 'starting' 0))
"""

_AO_CTRL_5 = """\
[
    ["defun", "mul2", ["n"], ["multiply", "n", 2]],
    ["print", ["concat", "'v='", ["mul2", 21]]]
]
"""

_FENLANG_CTRL_1 = """\
pack main
import ("fmt", "strings")

main <~ () -> () {
    // Flow pipes with strings package and fmt.Println
    "  hello fenlang  " |> strings.Trim |> strings.ToUpper |> fmt.Println
    var x int <- 40
    var y int
    (x + 2) -> y
    (y) |> fmt.Println
}
"""

_FENLANG_CTRL_2 = """\
pack main
import ("fmt")

add <~ (a int, b int) -> (int) {
    => (a + b)
}

classify <~ (score int) -> (string) {
    label <- when score {
        >= 90 -> "Xuat sac"
        >= 65 -> "Kha"
        >= 50 -> "Trung binh"
        default -> "Yeu"
    }
    => label
}

main <~ () -> () {
    (10, 20) |> add |> sum1
    (95, 70, 40) |=> classify <|> (c1, c2, c3)
    top <- 95 > 70 ? c1 : c2
    (sum1, c1, c2, c3, top) |> fmt.Println
}
"""

_FENLANG_CTRL_3 = """\
pack main
import ("fmt")

main <~ () -> () {
    // Queue/stack arrow operations and loop break/continue
    var q []int
    q << 10
    q << 20
    q << 30
    5 >> q
    first <: q
    q :> last
    acc <- first + last
    for i : [1..6] {
        i == 2 ? { >| }
        i == 5 ? { >> }
        acc <- acc + i
    }
    (acc, len(q)) |> fmt.Println
}
"""

_FENLANG_CTRL_4 = """\
pack main
import ("fmt")

Node <~ {
    id int
    done bool
    rel []Node

    Travel <~ () -> () {
        done ? { => () }
        done <- true
        (id) |> fmt.Println
        for neighbor : rel {
            () |> neighbor.Travel
        }
    }
}

main <~ () -> () {
    n3 <- Node{id: 3}
    n2 <- Node{id: 2, rel: [n3]}
    n1 <- Node{id: 1, rel: [n2, n3]}
    () |> n1.Travel
}
"""


SPECS = {
    'ao87056': (
        'ao',
        'Ao Lisp-like language on S-expressions and JSON-array ASTs (defun, =, if/else, for-each/range, + - * / %, ==/equals, ~/concat, print, tail recursion) / CPython WASI',
        'https://github.com/nirlanka/ao',
        [
            (_AO_CTRL_1, '123 456\n24\n'),
            (_AO_CTRL_2, '-27\nCorrect! :)\n'),
            (_AO_CTRL_3, '2\n9\n10\n11\n18\n'),
            (_AO_CTRL_4, 'starting 0\n0 + 1 = 1\n1 + 1 = 2\n2 + 1 = 3\ndone\n'),
            (_AO_CTRL_5, 'v=42\n'),
        ],
        [
            "(print 'unterminated)\n",
            '(unknown_fn 1 2)\n',
            '((= x 1) (= x 2))\n',
            '(print (/ 10 0))\n',
        ],
    ),
    'fenlang87056': (
        'fenlang',
        'Fenlang Flow-Oriented language (pack/import, <~ functions/structs, |> & |=>..<|> pipes, <-/->, << >> <: :>, ? : & when, for loops, => return, fmt.Println) / CPython WASI',
        'https://github.com/Nguyen-Agn/fenlang',
        [
            (_FENLANG_CTRL_1, 'HELLO FENLANG\n42\n'),
            (_FENLANG_CTRL_2, '30 Xuat sac Kha Yeu Xuat sac\n'),
            (_FENLANG_CTRL_3, '43 2\n'),
            (_FENLANG_CTRL_4, '1\n2\n3\n'),
        ],
        [
            'main <~ () -> () {\n    ("no pack") |> fmt.Println\n}\n',
            'pack main\nmain <~ () -> () {\n    ("unimported") |> fmt.Println\n}\n',
            'pack main\nimport ("fmt")\nmain <~ () -> () {\n    >>\n}\n',
            'pack main\nimport ("fmt")\nmain <~ () -> () {\n    (missing_var) |> fmt.Println\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87056a.py', k], tests, ref)
