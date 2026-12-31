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


def emit_eshkol(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(display "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'eshkol83043')


def emit_jspark(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'static MainClass {\n'
        '    def main() {\n'
        '        Console.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'jspark83043')


def emit_makeur(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '@ Type Main {\n'
        '    Valueless main() {\n'
        '        Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    }\n'
        '} $\n'
    )
    return _make_source(raw, prog, 'makeur83043')


wrap = {
    'eshkol83043': emit_eshkol,
    'jspark83043': emit_jspark,
    'makeur83043': emit_makeur,
}


# --- Positive controls & negative checks ---

_ESHKOL_CTRL_1 = """\
;; Forward-mode, nested, and Taylor-tower exact automatic differentiation
(display (derivative (lambda (x) (* x x x)) 2.0))
(newline)
(display (derivative (lambda (x) (derivative (lambda (y) (* y y y)) x)) 2.0))
(newline)
(display (derivative-n (lambda (x) (* x x x x x)) 2.0 3))
(newline)
(display (derivative-n (lambda (x) (expt x 30)) 7 1))
(newline)
"""

_ESHKOL_CTRL_2 = """\
;; Linear algebra, gradient, and curl vector calculus
(define A (reshape (vector 4.0 1.0 2.0 3.0) 2 2))
(define b (vector 7.0 10.0))
(display (solve A b 2))
(newline)
(display (det A))
(newline)
(display (gradient (lambda (v) (+ (* (vector-ref v 0) (vector-ref v 0)) (* 3.0 (vector-ref v 1)))) #(3.0 4.0)))
(newline)
(display (curl (lambda (p) (gradient (lambda (q) (+ (* (vector-ref q 0) (vector-ref q 1)) (vector-ref q 2))) p)) #(1.0 2.0 3.0)))
(newline)
"""

_ESHKOL_CTRL_3 = """\
;; Heterogeneous lists, type-name, region scoping, and typed assertions
(define mixed-list (list 42 "hello" (lambda (x) x) #(1.0 2.0 3.0)))
(with-region 'check
  (display (the integer (car mixed-list)))
  (newline)
  (display (map type-name mixed-list))
  (newline)
  (display (fold-left + 0 '(10 20 30 40)))
  (newline))
"""

_ESHKOL_CTRL_4 = """\
;; Symbolic diff, Taylor series, and tail-recursive named let
(display (diff (* x x) x))
(newline)
(display (taylor (lambda (x) (* (+ x 1) (+ x 1))) 1 2))
(newline)
(display (let loop ((n 6) (acc 1))
           (if (= n 0) acc (loop (- n 1) (* acc n)))))
(newline)
"""

_JSPARK_CTRL_1 = """\
// Basic class, trivial for loops, and Console output
static MainClass {
    def main() {
        for 4 {
            Console.print(i);
        }
        Console.println("");
        int sum = 0;
        for j : 5 {
            sum += j;
        }
        println("sum=" + sum);
    }
}
"""

_JSPARK_CTRL_2 = """\
/* Return-then cleanup semantics and field mutation */
static Holder {
    String obj = "active";

    def take() {
        return obj then obj = null;
    }

    def main() {
        String got = take();
        println("got=" + got + ",now=" + obj);
    }
}
"""

_JSPARK_CTRL_3 = """\
// Single-line :: blocks and list comprehensions with %% divisibility
static MathDemo {
    def is_prime(int i) {
        if (i < 2) :: return false;
        if ([x : i if i %% x] == 2) :: return true;
        return false;
    }

    def main() {
        for n : 12 :: if (is_prime(n)) :: Console.print(n + " ");
        println("");
    }
}
"""

_JSPARK_CTRL_4 = """\
static Algo {
    def fib(int n) {
        if (n <= 1) {
            return n;
        }
        return fib(n - 1) + fib(n - 2);
    }

    def main() {
        int k = 0;
        while (k < 6) {
            k++;
            if (k == 4) {
                continue;
            }
            if (k == 6) {
                break;
            }
            Console.print(fib(k) + ",");
        }
        println("done");
    }
}
"""

_MAKEUR_CTRL_1 = """\
</ Program delimited by @ ... $ with when loop and class field />
@ Type Counter {
    Ipok total;
    Valueless main() {
        total = 0;
        when (Ipok k = 1; k <= 5; k = k + 1) {
            total = total + k;
        }
        Print(total);
    }
} $
"""

_MAKEUR_CTRL_2 = """\
*** Alternate ^ ... # delimiters, However loop, Endthis break, and Sipok signed int
^ Type LoopTest {
    Valueless main() {
        Sipok n = -3;
        However (n < 5) {
            n = n + 2;
            if (n > 2) {
                Endthis;
            }
        }
        Print(n);
    }
} #
"""

_MAKEUR_CTRL_3 = """\
@ Type Base {
    Ipok factor = 3;
}
Type Worker Infer Base {
    Ipok fact(Ipok n) {
        if (n <= 1) {
            Respondwith 1;
        } else {
            Respondwith n * fact(n - 1);
        }
    }
    Valueless main() {
        Rational ok = true;
        if (ok && factor == 3) {
            Print(fact(5) + factor);
        }
    }
} $
"""

_MAKEUR_CTRL_4 = """\
@ Type ArraysAndStrings {
    Valueless main() {
        Ipok nums[3];
        nums[0] = 10;
        nums[1] = 20;
        nums[2] = nums[0] + nums[1];
        Craf mark = 'K';
        Sequence label = "sum=";
        Ipokf ratio = 2.5;
        Print(mark);
        Print(":");
        Print(label);
        Print(nums[2]);
        Print(":");
        Print(ratio);
    }
} $
"""


SPECS = {
    'eshkol83043': (
        'eshkol',
        'Eshkol Scheme-based mathematical computing language (define/lambda/let/with-region/the/tensors/matmul/solve/forward+Taylor+vector AD/symbolic diff/display) / CPython WASI',
        'https://github.com/tsotchke/eshkol',
        [
            (_ESHKOL_CTRL_1, '12.0\n12.0\n240.0\n96597172674395391805128210\n'),
            (_ESHKOL_CTRL_2, '#(1.1 2.6)\n10.0\n#(6.0 3.0)\n#(0.0 0.0 0.0)\n'),
            (_ESHKOL_CTRL_3, '42\n(integer string procedure tensor)\n100\n'),
            (_ESHKOL_CTRL_4, '(+ x x)\n(4 4 1)\n720\n'),
        ],
        [
            '(display (the integer "oops"))\n',
            '(display missing_symbol)\n',
            '(display (/ 10 0))\n',
        ],
    ),
    'jspark83043': (
        'JSpark',
        'JSpark JVM-targeted language (static class/def/for N/for v : N/:: single-line blocks/if/list comprehensions [x : n if cond]/%%/return..then/println) / CPython WASI',
        'https://github.com/kmecpp/JSpark',
        [
            (_JSPARK_CTRL_1, '0123\nsum=10\n'),
            (_JSPARK_CTRL_2, 'got=active,now=null\n'),
            (_JSPARK_CTRL_3, '2 3 5 7 11 \n'),
            (_JSPARK_CTRL_4, '1,1,2,5,done\n'),
        ],
        [
            'static Empty { def helper() { println("hi"); } }\n',
            'static Bad { def main() { println(unknown_var); } }\n',
            'static Zero { def main() { println(10 / 0); } }\n',
        ],
    ),
    'makeur83043': (
        'Make-UrProgammingLang',
        'Make-UrProgammingLang OOP language (@/^..$/# delimiters, Type/Infer classes, Ipok/Sipok/Craf/Sequence/Ipokf/Rational/Valueless, if/else, However, when, Respondwith/Endthis, Print) / CPython WASI',
        'https://github.com/Megamind22/Make-UrProgammingLang',
        [
            (_MAKEUR_CTRL_1, '15'),
            (_MAKEUR_CTRL_2, '3'),
            (_MAKEUR_CTRL_3, '123'),
            (_MAKEUR_CTRL_4, 'K:sum=30:2.5'),
        ],
        [
            'Type MissingDelims { Valueless main() { Print("no"); } }\n',
            '@ Type BadSign { Valueless main() { Ipok u = -5; Print(u); } } $\n',
            '@ Type BadBreak { Valueless main() { Endthis; } } $\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83043a.py', k], tests, ref)
