import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\b':
            out.append('\\b')
        elif ch == '\f':
            out.append('\\f')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_red(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '^':
            out.append('^^')
        elif ch == '"':
            out.append('^"')
        elif ch == '\n':
            out.append('^/')
        elif ch == '\t':
            out.append('^-')
        elif o < 32 or o >= 127:
            out.append(f'^({o:02X})')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_quadr(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '&':
            out.append('\\&')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\b':
            out.append('\\b')
        elif ch == '\f':
            out.append('\\f')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _make_source(raw, text, k):
    assert raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_red(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'Red []\nprin "' + _esc_red(a) + D + _esc_red(b) + '"\n', 'red64002')


def emit_limbo(raw):
    a, b = raw.split(D)
    return _make_source(
        raw,
        'implement Emit;\ninclude "sys.m";\nsys: Sys;\nEmit: module {};\ninit() {\n  sys->print("%s", "'
        + _esc_dq(a)
        + D
        + _esc_dq(b)
        + '");\n}\n',
        'limbo64002',
    )


def emit_koberic(raw):
    a, b = raw.split(D)
    return _make_source(raw, '(int main () (print "' + _esc_dq(a) + D + _esc_dq(b) + '") (return 0))\n', 'koberic64002')


def emit_lush(raw):
    a, b = raw.split(D)
    return _make_source(raw, '(write "' + _esc_dq(a) + D + _esc_dq(b) + '")\n', 'lush64002')


def emit_dak(raw):
    a, b = raw.split(D)
    return _make_source(raw, '(write "' + _esc_dq(a) + D + _esc_dq(b) + '")\n', 'dak64002')


def emit_clike(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'void main() {\n  write("' + _esc_dq(a) + D + _esc_dq(b) + '");\n}\n', 'clike64002')


def emit_quadr(raw):
    a, b = raw.split(D)
    return _make_source(raw, _esc_quadr(a) + D + _esc_quadr(b), 'quadr64002')


def dyn(d, k='red64002'):
    if k == 'red64002':
        return _esc_red(d)
    if k == 'quadr64002':
        return _esc_quadr(d)
    return _esc_dq(d)


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('std.out.puts(' + json.dumps(a + m + b) + '.split(' + json.dumps(m) + ').join("' + D + '"));\n')
    s.raw = t
    return s


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('print(' + ascii(a + m + b) + '.replace(' + repr(m) + ', "' + D + '"), end="")\n')
    s.raw = t
    return s


SPECS = {
    'red64002': (
        'Red',
        'Homoiconic REBOL-inspired block/series language (func, either, foreach, series, caret strings) / CPython WASI',
        'www.red-lang.org',
        emit_red,
        [
            (
                'Red []\n'
                'fact: func [n] [either n <= 1 [1] [n * fact (n - 1)]]\n'
                'print fact 5\n',
                '120\n',
            ),
            (
                'Red []\n'
                'blk: [10 12 20]\n'
                'total: 0\n'
                'foreach x blk [total: total + x]\n'
                'append blk 8\n'
                'prin rejoin [total ":" length? blk]\n',
                '42:4',
            ),
            (
                'Red []\n'
                'repeat i 4 [prin i]\n',
                '1234',
            ),
            (
                emit_red('a"b^c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b^c\nd\nZ',
            ),
        ],
        'Red []\nprint undefined_word\n',
    ),
    'limbo64002': (
        'Limbo',
        'Inferno OS concurrent CSP language (implement, chan of, spawn, <-=, alt, sys->print) / CPython WASI',
        'en.wikipedia.org/wiki/Limbo_(programming_language)',
        emit_limbo,
        [
            (
                'implement AltDemo;\n'
                'include "sys.m";\n'
                'sys: Sys;\n'
                'AltDemo: module {};\n'
                'worker(ch: chan of string, msg: string) {\n'
                '  ch <-= msg;\n'
                '}\n'
                'init() {\n'
                '  c1 := chan of string;\n'
                '  c2 := chan of string;\n'
                '  spawn worker(c1, "A");\n'
                '  spawn worker(c2, "B");\n'
                '  for (i := 0; i < 2; i = i + 1) {\n'
                '    alt {\n'
                '      s := <-c1 => sys->print("%s", s);\n'
                '      s := <-c2 => sys->print("%s", s);\n'
                '    }\n'
                '  }\n'
                '}\n',
                'AB',
            ),
            (
                'implement Pipe;\n'
                'include "sys.m";\n'
                'sys: Sys;\n'
                'Pipe: module {};\n'
                'gen(ch: chan of int, n: int) {\n'
                '  for (i := 1; i <= n; i = i + 1)\n'
                '    ch <-= i * i;\n'
                '}\n'
                'init() {\n'
                '  ch := chan of int;\n'
                '  spawn gen(ch, 4);\n'
                '  sum := 0;\n'
                '  for (i := 0; i < 4; i = i + 1)\n'
                '    sum = sum + (<-ch);\n'
                '  sys->print("%d\\n", sum);\n'
                '}\n',
                '30\n',
            ),
            (
                'implement Fact;\n'
                'include "sys.m";\n'
                'sys: Sys;\n'
                'Fact: module {};\n'
                'fact(n: int): int {\n'
                '  if (n <= 1) return 1;\n'
                '  else return n * fact(n - 1);\n'
                '}\n'
                'init() {\n'
                '  sys->print("%d", fact(5));\n'
                '}\n',
                '120',
            ),
            (
                emit_limbo('a"b%c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b%c\\d\ne\nZ',
            ),
        ],
        'implement Bad;\ninit() {\n  c := chan of int;\n  x := <-c;\n}\n',
    ),
    'koberic64002': (
        'Kobeři-C',
        'S-expression statically-typed OOP language compiling to C (class inheritance, overloading, chained cmp) / CPython WASI',
        'github.com/fpeterek/Koberi-C',
        emit_koberic,
        [
            (
                '(int main ()\n'
                '  (print (add 3 4) ":" (add 1.5 2.5) "\\n")\n'
                '  (return 0))\n'
                '(int add ((int a) (int b)) (return (+ a b)))\n'
                '(double add ((double a) (double b)) (return (+ a b)))\n',
                '7:4\n',
            ),
            (
                '(class Counter\n'
                '  (var n 10)\n'
                '  (defun inc ((int d)) (set self.n (+ self.n d)) (return self.n)))\n'
                '(class FancyCounter : Counter\n'
                '  (defun doubleInc ((int d)) (return (self.inc (* d 2)))))\n'
                '(int main ()\n'
                '  (var c (new FancyCounter))\n'
                '  (print (c.doubleInc 16))\n'
                '  (return 0))\n',
                '42',
            ),
            (
                '(int main ()\n'
                '  (if (< 1 2 3) (print "ASC:") (print "NO:"))\n'
                '  (if (equals 7 7 7) (print "EQ"))\n'
                '  (return 0))\n',
                'ASC:EQ',
            ),
            (
                emit_koberic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(int main () (print (missing_fn 1)))\n',
    ),
    'lush64002': (
        'Lush',
        'LeCun/Bottou Lisp Universal Shell numerical/tensor language (de, matrix m*m, idx-sum, printf) / CPython WASI',
        'pldb.io/concepts/lush.html',
        emit_lush,
        [
            (
                '(let ((a [[1 2] [3 4]])\n'
                '      (b [[5 6] [7 8]]))\n'
                '  (let ((c (m*m a b)))\n'
                '    (printf "%d:%d\\n" (c 0 0) (idx-sum c))))\n',
                '19:134\n',
            ),
            (
                '(de fib (n)\n'
                '  (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))\n'
                '(let* ((a (fib 6)) (b (* a 2)))\n'
                '  (printf "%d:%d" a b))\n',
                '8:16',
            ),
            (
                '(setq s 0)\n'
                '(for (i 1 4)\n'
                '  (setq s (+ s (* i i))))\n'
                '(write s)\n',
                '30',
            ),
            (
                emit_lush('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(printf "%d" undefined_symbol)\n',
    ),
    'dak64002': (
        'Dak',
        'Naitik Shah Lisp-to-JS language with quasiquote macros, closures, let, and try/catch / CPython WASI',
        'github.com/daaku/dak',
        emit_dak,
        [
            (
                '(macro unless [cond ...body]\n'
                '  `(if (not ,cond) (do ,@body)))\n'
                '(unless false (prn (+ 40 2)))\n',
                '42\n',
            ),
            (
                '(fn make-adder [x] (fn [y] (+ x y)))\n'
                '(let [add5 (make-adder 5)]\n'
                '  (write (add5 7)))\n',
                '12',
            ),
            (
                '(let [i 3 s 0]\n'
                '  (while (> i 0)\n'
                '    (set s (+ s i))\n'
                '    (-- i))\n'
                '  (try (throw "err") (catch e (prn s))))\n',
                '6\n',
            ),
            (
                emit_dak('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(prn undefined_dak_symbol)\n',
    ),
    'clike64002': (
        'clike',
        'Combinatorylogic extensible C-like language (AST macros, string interpolation $(), C types) / CPython WASI',
        'github.com/combinatorylogic/clike',
        emit_clike,
        [
            (
                'macro sq(x) { (x * x) }\n'
                'int main() {\n'
                '  puts($"sum=$(sq(3) + sq(4))");\n'
                '  return 0;\n'
                '}\n',
                'sum=25\n',
            ),
            (
                'int main() {\n'
                '  int acc = 0;\n'
                '  for (int i = 1; i <= 5; i++) {\n'
                '    acc = acc + i;\n'
                '  }\n'
                '  printf("%d:%s", acc, "ok");\n'
                '  return 0;\n'
                '}\n',
                '15:ok',
            ),
            (
                'int fib(int n) {\n'
                '  if (n < 2) return n;\n'
                '  return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'void main() {\n'
                '  write(fib(10));\n'
                '}\n',
                '55',
            ),
            (
                emit_clike('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'void helper() { puts("missing main"); }\n',
    ),
    'quadr64002': (
        'QuadR',
        'Dyalog APL PCRE regex search-and-replace language (chained pattern/transform & PCRE case escapes) / CPython WASI',
        'github.com/abrudz/QuadRS',
        emit_quadr,
        [
            (
                '^$\n'
                '(\\d+)-([a-z]+)\n'
                '42-hello\n'
                '\\2:\\1',
                'hello:42',
            ),
            (
                '^$\n'
                '([a-z]+) ([a-z]+)\n'
                'alpha beta\n'
                '\\U1-\\u2',
                'ALPHA-Beta',
            ),
            (
                '^$\n'
                '\\w+\n'
                'a1 b2\n'
                '[&]',
                '[a1] [b2]',
            ),
            (
                emit_quadr('a\\b&c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a\\b&c\nd\nZ',
            ),
        ],
        '[unclosed_regex\nfoo',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
refs = {k: ref for k, (_, _, ref, _, _, _) in SPECS.items()}
tests = {k: tlist for k, (_, _, _, _, tlist, _) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tlist, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64002a.py', k], tlist, ref)
