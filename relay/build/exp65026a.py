import json

D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape(s):
    assert s.isascii(), "Source must be ASCII"
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif 32 <= o < 127: out.append(c)
        else: out.append(f'\\x{o:02x}')
    return ''.join(out)

def _chunks(s, size=16384):
    return [s[i:i+size] for i in range(0, len(s), size)]

def _wrap_maple(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = [f'printf("%s", "{_escape(c)}");\n' for c in _chunks(left)]
    parts.append(f'printf("%s", "{D}");\n')
    parts.extend(f'printf("%s", "{_escape(c)}");\n' for c in _chunks(right))
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_mimium(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['fn dsp() -> float {\n']
    for c in _chunks(left):
        parts.append(f'  print("{_escape(c)}");\n')
    parts.append(f'  print("{D}");\n')
    for c in _chunks(right):
        parts.append(f'  print("{_escape(c)}");\n')
    parts.append('  0.0\n}\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_sporth(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = [f'"{_escape(c)}" print\n' for c in _chunks(left)]
    parts.append(f'"{D}" print\n')
    parts.extend(f'"{_escape(c)}" print\n' for c in _chunks(right))
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_parenscript(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = [f'(chain process stdout (write "{_escape(c)}"))\n' for c in _chunks(left)]
    parts.append(f'(chain process stdout (write "{D}"))\n')
    parts.extend(f'(chain process stdout (write "{_escape(c)}"))\n' for c in _chunks(right))
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_objvlisp(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = [f'(princ "{_escape(c)}")\n' for c in _chunks(left)]
    parts.append(f'(princ "{D}")\n')
    parts.extend(f'(princ "{_escape(c)}")\n' for c in _chunks(right))
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_hilde(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['module body Relay is\n  function main(): ExitCode is\n']
    for c in _chunks(left):
        parts.append(f'    print("{_escape(c)}");\n')
    parts.append(f'    print("{D}");\n')
    for c in _chunks(right):
        parts.append(f'    print("{_escape(c)}");\n')
    parts.append('    return ExitSuccess();\n  end;\nend module body.\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res

def dyn(d, k):
    return d

def _marker(s):
    i = 0
    while True:
        m = f'@T{i}@'
        if m not in s:
            return m
        i += 1

def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    m = _marker(a + b)
    return f"std.out.puts(({json.dumps(a + m + b)}).split({json.dumps(m)}).join('{D}'));\n"

def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    m = _marker(a + b)
    return f"print({repr(a + m + b)}.replace({repr(m)}, '{D}'), end='')\n"

wrap = {
    'maple65026': _wrap_maple,
    'mimium65026': _wrap_mimium,
    'sporth65026': _wrap_sporth,
    'parenscript65026': _wrap_parenscript,
    'objvlisp65026': _wrap_objvlisp,
    'hilde65026': _wrap_hilde,
}

labels = {
    'maple65026': ['Maple', 'Symbolic polynomial algebra, exact rationals, proc..end proc, seq/diff/expand/subs and printf / CPython WASI'],
    'mimium65026': ['mimium', 'Functional reactive audio/DSP language with fn, self stateful feedback, pipes |> and @ scheduling / CPython WASI'],
    'sporth65026': ['sporth', 'Forth-like RPN stack audio/DSP language with p/pset parameter registers, var/set/get and print / CPython WASI'],
    'parenscript65026': ['Parenscript', 'Lisp-to-JS DSL with create, @ property access, chain calls, defmacro quasiquote and dotimes / CPython WASI'],
    'objvlisp65026': ['ObjVlisp', 'Reflective 2-root metaclass OOP Lisp (Object & Class, send, sendSuper, defmethod, custom metaclasses) / CPython WASI'],
    'hilde65026': ['Hilde', 'Linear-typed deterministic systems language (module body, requires/ensures contracts, Linear ownership) / CPython WASI'],
}

tests = {
    'maple65026': [
        ('p := expand((x + 2)^3): d := diff(p, x): subs(x = 1, d);', '27\n'),
        ('fact := proc(n) local i, r; r := 1; for i from 2 to n do r := r * i; od; return r; end proc: printf("%d\\n", fact(6));', '720\n'),
        ('s := seq(1/i, i = 1..3): printf("%a\\n", s[1] + s[2] + s[3]);', '11/6\n'),
    ],
    'mimium65026': [
        ('fn acc(inc: float) -> float { self + inc }\nfn dsp() -> float {\n  println(acc(2.5))\n  println(acc(2.5))\n  println(acc(5.0))\n  0.0\n}\n', '2.5\n5.0\n10.0\n'),
        ('fn apply_twice(f, x) { x |> f |> f }\nfn dsp() -> float {\n  let inc = |n| n + 3\n  println(apply_twice(inc, 4))\n  0.0\n}\n', '10\n'),
        ('fn counter(inc: float) -> float { self + inc }\nfn tick() {\n  let v = counter(10.0)\n  println(v)\n  if v < 30.0 { tick@(now + 1.0) }\n}\ntick@1.0\nfn dsp() -> float { 0.0 }\n', '10.0\n20.0\n30.0\n'),
    ],
    'sporth65026': [
        ('440 0 pset 2 1 pset 0 p 1 p / print', '220\n'),
        ('3 4 5 rot * + print', '19\n'),
        ('_x var 7 _x set _x get 6 mul print', '42\n'),
    ],
    'parenscript65026': [
        ('(var obj (create :x 10 :y 32))\n(setf (@ obj z) (+ (@ obj x) (@ obj y)))\n(chain console (log (@ obj z)))', '42\n'),
        ('(defmacro twice (expr) `(+ ,expr ,expr))\n(var s 0)\n(dotimes (i 4) (setf s (+ s (twice i))))\n(chain console (log s))', '12\n'),
        ('(defun fact (n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n(chain console (log (fact 5)))', '120\n'),
    ],
    'objvlisp65026': [
        ("(define Point (send Class 'new :name 'Point :supers (list Object) :i-v '(x y)))\n(defmethod Point 'sum () (+ (slot-value self 'x) (slot-value self 'y)))\n(define p (send Point 'new :x 19 :y 23))\n(princ (send p 'sum))", '42'),
        ("(define A (send Class 'new :name 'A :supers (list Object) :i-v '(v)))\n(defmethod A 'calc () (* (slot-value self 'v) 2))\n(define B (send Class 'new :name 'B :supers (list A) :i-v '()))\n(defmethod B 'calc () (+ (sendSuper 'calc) 1))\n(define b (send B 'new :v 10))\n(princ (eq (send Class 'class) Class))\n(princ \" \")\n(princ (send b 'calc))", 'true 21'),
        ("(define CountingMeta (send Class 'new :name 'CountingMeta :supers (list Class) :i-v '(count)))\n(defmethod CountingMeta 'new (&rest args)\n  (set-slot! self 'count (+ (or (slot-value self 'count) 0) 1))\n  (sendSuper 'new))\n(define Item (send CountingMeta 'new :name 'Item :supers (list Object) :i-v '() :count 0))\n(send Item 'new)\n(send Item 'new)\n(princ (slot-value Item 'count))", '2'),
    ],
    'hilde65026': [
        ('module body Example.HelloWorld is\n  function main(): ExitCode is\n    printLn("Hello, world!");\n    return ExitSuccess();\n  end;\nend module body.\n', 'Hello, world!\n'),
        ('module body Math.Demo is\n  function sq(n: Int32): Int32 requires n >= 0 ensures result >= 0 is\n    return n * n;\n  end;\n  function main(): ExitCode is\n    printLn(sq(7));\n    return ExitSuccess();\n  end;\nend module body.\n', '49\n'),
        ('module body Lin.Demo is\n  function useToken(t: Linear): Int32 is\n    consume(t);\n    return 42;\n  end;\n  function main(): ExitCode is\n    let tok: Linear := linear(1);\n    printLn(useToken(tok));\n    return ExitSuccess();\n  end;\nend module body.\n', '42\n'),
    ],
}

bad = {
    'maple65026': ['1 + ;', 'printf("%d", missing_var);', '1 / 0;'],
    'mimium65026': ['fn broken( { 1 }', 'fn dsp() -> float { println(undef_var); 0.0 }', 'fn dsp() -> float { 1.0 / 0.0 }'],
    'sporth65026': ['+', '1 0 /', '99 p'],
    'parenscript65026': ['(+ 1 2', '(undefined_fn 3)', '(/ 1 0)'],
    'objvlisp65026': ["(send Object 'nonexistent)", "(slot-value Object 'missing)", '(send 1'],
    'hilde65026': [
        'module body Bad.UAM is\n  function useToken(t: Linear): Int32 is\n    consume(t);\n    return 1;\n  end;\n  function main(): ExitCode is\n    let tok: Linear := linear(1);\n    useToken(tok);\n    useToken(tok);\n    return ExitSuccess();\n  end;\nend module body.\n',
        'module body Bad.Leak is\n  function main(): ExitCode is\n    let tok: Linear := linear(1);\n    return ExitSuccess();\n  end;\nend module body.\n',
        'module body Bad.Req is\n  function f(n: Int32): Int32 requires n >= 0 is return n; end;\n  function main(): ExitCode is\n    printLn(f(-1));\n    return ExitSuccess();\n  end;\nend module body.\n',
    ],
}

refs = {
    'maple65026': 'en.wikipedia.org/wiki/Maple_(software)',
    'mimium65026': 'pldb.io/concepts/mimium.html',
    'sporth65026': 'pldb.io/concepts/sporth.html',
    'parenscript65026': 'pldb.io/concepts/parenscript.html',
    'objvlisp65026': 'pldb.io/concepts/objvlisp.html',
    'hilde65026': 'pldb.io/concepts/hilde.html',
}

def register(reg):
    for k in ('maple65026', 'mimium65026', 'sporth65026', 'parenscript65026', 'objvlisp65026', 'hilde65026'):
        reg(k, 'python', ['-B', '/tools/exp65026a.py', k], tests[k], refs[k])
