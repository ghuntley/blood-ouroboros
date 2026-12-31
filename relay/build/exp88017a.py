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


def emit_phage(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('phage wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'phage88017')


def emit_becode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('becode wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'becode88017')


def emit_veyl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('veyl wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'output("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'veyl88017')


wrap = {
    'phage88017': emit_phage,
    'becode88017': emit_becode,
    'veyl88017': emit_veyl,
}


# --- Positive controls & negative checks ---

_PHAGE_CTRL_1 = """\
// Immutability of captured bindings and lexical vs dynamic/non-scope forms
(def a 1)
(print a)
(fn pr () (print a))
(def a 2)
(print a)
(pr)

(fn lex () x)
(dfn dyn () x)
(def x 9)
(print (dyn))
((s\\ () (def leaked 42)))
(print leaked)
"""

_PHAGE_CTRL_2 = """\
// Homoiconic quote/eval, currying, pipes, and list comprehensions
(def q (quote (+ 1 2 3 4)))
(print (eval q) (car q) (cddr q))

(def add3 (+ 3))
(print (add3 5))

(def p (pipe (+ 1) (* 3) (+ 4)))
(print (p 5) (p 2 3 5))

(print (comp (list 1 2 3) x (list 4 5) y (* x y)))
"""

_PHAGE_CTRL_3 = """\
// Recursion via named fn, rec self-reference, fold, and factorial pipe
(fn fact (n) (if (<= n 0) 1 (* n (fact (- n 1)))))
(def fact_pipe (pipe upto prod))
(def sum_rec (\\ (lst) (if (= lst ()) 0 (+ (car lst) (rec (cdr lst))))))
(def sum_fold (fold 0 +))

(print (fact 5) (fact_pipe 5) (sum_rec (list 10 20 30)) (sum_fold (list 1 2 3 4)))
"""

_PHAGE_CTRL_4 = """\
// Forms (dsfm), variadic args/rest, and nested list accessors
(dsfm defs () (map (apply def) args))
(defs
  (u 10)
  (v (+ 20 5)))
(print u v)

(print ((\\ (a b) (list args rest (- a b))) 7 2 8 9))
(def nested (quote ((1 (2 3) 4) 5 6)))
(print (caar nested) (cadar nested) (cdr (cadar nested)))
"""

_BECODE_CTRL_1 = """\
name is "Ada"
age is 12
if age is greater than or equal to 18 then
    print name + " is an adult"
otherwise
    print name + " is still learning"
end
if age is equal to 12 and not (age is less than 10) then
    print "exact 12"
end
"""

_BECODE_CTRL_2 = """\
total is 0
for i from 1 to 5 then
    total is total + i
    if i is equal to 3 then
        print "mid=" + str(total)
    end
end
print "sum=" + str(total)
"""

_BECODE_CTRL_3 = """\
define fib(n) then
    if n is less than or equal to 1 then
        return n
    end
    return fib(n - 1) + fib(n - 2)
end

print "fib(7)=" + str(fib(7))
"""

_BECODE_CTRL_4 = """\
x is 200
dx is 3
steps is 0
while steps is less than 4 then
    x is x + dx
    if x is greater than 205 or x is less than 0 then dx is -dx end
    steps is steps + 1
end
print "x=" + str(x) + " dx=" + str(dx)
"""

_VEYL_CTRL_1 = """\
/< Variables, optional types, maps, tuples, and interpolation
word = "Hello"
int number = 42
map hash_map = {"a": 10, "b": 20, "c": 30}
tup = (1, 2, 3, 4, 5)
if (hash_map["a"] == 10) && (tup[4] == 5)
{
    output(f("{word} #{number} ok"))
}
"""

_VEYL_CTRL_2 = """\
/< Bubble sort function, load indexing, length, and call
public vector func bubble(lst)
{
    lens = length(lst)
    for i in range(lens)
    {
        for k in range(lens - 1)
        {
            x = lst[k]
            y = lst[k + 1]
            if (x > y)
            {
                load lst[k] = y
                load lst[k + 1] = x
            }
        }
    }
    return lst
}

unsorted = [5, 1, 4, 2, 3]
sorted_lst = call bubble(unsorted)
output("sorted:", sorted_lst)
"""

_VEYL_CTRL_3 = """\
/< While loop, break/continue, else-if chain, and .as(int)
n = "15".as(int)
acc = 0
i = 0
while (True) {
    i = i + 1
    if (i > 6) {
        break
    }
    else if (i % 2 == 0) {
        continue
    }
    else {
        acc = acc + i
    }
}
output("n+acc=", n + acc)
"""

_VEYL_CTRL_4 = """\
/< Class with <const> constructor, public/private methods, and recursion
class Counter {
    private step = 1

    <const>(start, step_val) {
        this.val = start
        this.step = step_val
    }

    public func advance(times) {
        for k in range(times) {
            this.val = this.val + this.step
        }
        return this.val
    }
}

c = Counter(10, 4)
output("val=", c.advance(3))
"""


SPECS = {
    'phage88017': (
        'phage',
        'Phage functional homoiconic Lisp-syntax language (// comments, def/fn/sfn/dfn/dsfn/fm/dsfm/lambdas, currying, quote/eval/apply, car/cdr, pipe/comp/fold) / CPython WASI',
        'https://github.com/414owen/phage',
        [
            (_PHAGE_CTRL_1, '1\n2\n1\n9\n42\n'),
            (_PHAGE_CTRL_2, '10 + (2 3 4)\n8\n22 37\n(4 5 8 10 12 15)\n'),
            (_PHAGE_CTRL_3, '120 120 60 10\n'),
            (_PHAGE_CTRL_4, '10 25\n((7 2 8 9) (8 9) 5)\n1 (2 3) (3)\n'),
        ],
        [
            '(print missing_var)\n',
            '(def a (quote (+ 1 2)))\n(a)\n',
            '(print (+ 1 "unterminated)\n',
            '(car ())\n',
        ],
    ),
    'becode88017': (
        'becode',
        'BeCode beginner-friendly imperative language (is assignment, natural comparisons, if/then/otherwise/end, for-from-to-then-end, while, define/return, print, str) / CPython WASI',
        'https://github.com/n1ckb4k/becode',
        [
            (_BECODE_CTRL_1, 'Ada is still learning\nexact 12\n'),
            (_BECODE_CTRL_2, 'mid=6\nsum=15\n'),
            (_BECODE_CTRL_3, 'fib(7)=13\n'),
            (_BECODE_CTRL_4, 'x=200 dx=-3\n'),
        ],
        [
            'print unknown_var\n',
            'if 1 is equal to 1 then\n    print "unclosed"\n',
            'print "unterminated\n',
            'return 5\n',
        ],
    ),
    'veyl88017': (
        'Veyl-Programming-Language',
        'Veyl brace-scoped imperative/OOP language (/< comments, optional types, output/f-strings, vect/map/tup, if/else if/else, for-in-range, while, func/call, class/<const>) / CPython WASI',
        'https://github.com/AlternateNicko/Veyl-Programming-Language',
        [
            (_VEYL_CTRL_1, 'Hello #42 ok\n'),
            (_VEYL_CTRL_2, 'sorted: [1, 2, 3, 4, 5]\n'),
            (_VEYL_CTRL_3, 'n+acc= 24\n'),
            (_VEYL_CTRL_4, 'val= 22\n'),
        ],
        [
            'output(undefined_symbol)\n',
            'if (1 == 1) { output("unclosed")\n',
            'output("unterminated)\n',
            'class S { private func secret() { return 1 } }\ns = S()\noutput(s.secret())\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88017a.py', k], tests, ref)
