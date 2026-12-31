"""exp64019a: 7 distinct publicly specified languages from exp640/part19.csv.

Languages:
  - racket64019:       Racket
  - brachylog64019:    Brachylog
  - sidef64019:        Sidef
  - xl64019:           XL
  - arkscript64019:    ArkScript
  - hugo64019:         HUGO
  - objectscript64019: ObjectScript
"""

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'racket64019': ['Racket', '#lang racket with struct, match, for/list, for/fold, hash, and display / CPython WASI'],
    'brachylog64019': ['Brachylog', 'Declarative relational and CLP(FD)-style backtracking golf language / CPython WASI'],
    'sidef64019': ['Sidef', 'Perl/Ruby-inspired multi-paradigm language with func, class, #{}, print and say / CPython WASI'],
    'xl64019': ['XL', 'Christophe de Dinechin extensible concept language with is rewrite rules and write / CPython WASI'],
    'arkscript64019': ['ArkScript', 'Lisp-like scripting language with let, mut, set, fun, {} scopes and puts / CPython WASI'],
    'hugo64019': ['HUGO', 'Kent Tessman interactive fiction language with routine init/main, rooms and print ; / CPython WASI'],
    'objectscript64019': ['ObjectScript', 'UnitPoint JS/Lua/Ruby/PHP hybrid with {|x| _F} closures, multi-return, .. and echo / CPython WASI'],
}

refs = {
    'racket64019': 'github.com/racket/racket',
    'brachylog64019': 'github.com/JCumin/Brachylog',
    'sidef64019': 'github.com/trizen/sidef',
    'xl64019': 'github.com/c3d/xl',
    'arkscript64019': 'github.com/ArkScript-lang/Ark',
    'hugo64019': 'pldb.io/concepts/hugo.html',
    'objectscript64019': 'github.com/unitpoint/objectscript',
}

tests = {
    'racket64019': [
        (
            '#lang racket\n'
            '(struct pt (x y) #:transparent)\n'
            '(define (describe p)\n'
            '  (match p\n'
            '    [(pt 0 0) "origin"]\n'
            '    [(pt x y) (~a x "," y ":" (+ (* x x) (* y y)))]))\n'
            '(displayln (describe (pt 3 4)))\n',
            '3,4:25\n',
        ),
        (
            '#lang racket\n'
            '(define sqs (for/list ([i (in-range 1 6)]) (* i i)))\n'
            '(define tot (for/fold ([acc 0]) ([v sqs]) (+ acc v)))\n'
            '(printf "s=~a;t=~a~n" sqs tot)\n',
            's=(1 4 9 16 25);t=55\n',
        ),
        (
            '#lang racket\n'
            '(define h (hash "a" 10 "b" 25))\n'
            '(display (string-append "k=" (~a (+ (hash-ref h "a") (hash-ref h "b")))))\n',
            'k=35',
        ),
    ],
    'brachylog64019': [
        (
            '"Hello, Brachylog!"w',
            'Hello, Brachylog!',
        ),
        (
            '["alpha",":",["b","c"]c]cw',
            'alpha:bc',
        ),
        (
            '{[1,2,3,4]+;0}w',
            '10',
        ),
        (
            '[2,3,4]e{#p;1=2}w',
            '2',
        ),
    ],
    'sidef64019': [
        (
            'class Box(w, h) {\n'
            '    method area() { return (w * h); }\n'
            '}\n'
            'var b = Box(6, 7);\n'
            'say("area=#{b.area()}");\n',
            'area=42\n',
        ),
        (
            'func fact(n) {\n'
            '    if (n <= 1) { return 1; }\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'var sum = 0;\n'
            'for i in (1 .. 5) {\n'
            '    sum += fact(i);\n'
            '}\n'
            'printf("sum=%d\\n", sum);\n',
            'sum=153\n',
        ),
        (
            'var xs = [10, 20, 30];\n'
            'print("j=" + xs.join("-") + "#" + xs.sum());\n',
            'j=10-20-30#60',
        ),
    ],
    'xl64019': [
        (
            'fact 0 is 1\n'
            'fact N is N * fact(N - 1)\n'
            'writeln "fact(6)=" + fact 6\n',
            'fact(6)=720\n',
        ),
        (
            'sum := 0\n'
            'i := 1\n'
            'while i <= 5 loop\n'
            '    if i mod 2 = 1 then\n'
            '        sum := sum + i * i\n'
            '    i := i + 1\n'
            'write "odd_sq=", sum\n',
            'odd_sq=35',
        ),
        (
            'classify 0 is "zero"\n'
            'classify N is\n'
            '    if N > 0 then\n'
            '        "pos"\n'
            '    else\n'
            '        "neg"\n'
            'writeln classify(-3), ":", classify(0), ":", classify(9)\n',
            'neg:zero:pos\n',
        ),
    ],
    'arkscript64019': [
        (
            '(let make_acc (fun (start) {\n'
            '  (mut acc start)\n'
            '  (fun (delta) {\n'
            '    (set acc (+ acc delta))\n'
            '    acc\n'
            '  })\n'
            '}))\n'
            '(let c (make_acc 10))\n'
            '(c 5)\n'
            '(print "acc=" (c 7))\n',
            'acc=22\n',
        ),
        (
            '(let xs [3 1 4 1 5])\n'
            '(mut i 0)\n'
            '(mut total 0)\n'
            '(while (< i (len xs)) {\n'
            '  (set total (+ total (@ xs i)))\n'
            '  (set i (+ i 1))\n'
            '})\n'
            '(puts "sum=" total)\n',
            'sum=14',
        ),
        (
            '(let greet r"a\\nb")\n'
            '(print greet "|" (if (= (len greet) 4) "ok" "no"))\n',
            'a\\nb|ok\n',
        ),
    ],
    'hugo64019': [
        (
            'global score = 0\n'
            'room hall "Great Hall" {\n'
            '    points 15\n'
            '}\n'
            'routine init {\n'
            '    score = hall.points\n'
            '}\n'
            'routine main {\n'
            '    print hall.name, ":", score;\n'
            '}\n',
            'Great Hall:15',
        ),
        (
            'routine sum_to(n) {\n'
            '    local s = 0\n'
            '    local i\n'
            '    for (i = 1; i <= n; i++)\n'
            '        s += i\n'
            '    return s\n'
            '}\n'
            'routine main {\n'
            '    print "L1^L2"\n'
            '    print sum_to(6);\n'
            '}\n',
            'L1\nL2\n21',
        ),
        (
            'routine main {\n'
            '    local x = 4\n'
            '    if x > 3 {\n'
            '        print "gt";\n'
            '    } else {\n'
            '        print "le";\n'
            '    }\n'
            '    print " caret:\\^";\n'
            '}\n',
            'gt caret:^',
        ),
    ],
    'objectscript64019': [
        (
            'function pair(x) {\n'
            '    return x + 1, x * x;\n'
            '}\n'
            'var a, b = pair(5);\n'
            'echo(a .. ":" .. b);\n',
            '6:25',
        ),
        (
            'var fact = {|n| n <= 1 ? 1 : n * _F(n - 1)}(6);\n'
            'print("fact=" .. fact);\n',
            'fact=720\n',
        ),
        (
            'class Vec {\n'
            '    function constructor(x, y) {\n'
            '        this.x = x;\n'
            '        this.y = y;\n'
            '    }\n'
            '    function norm2() {\n'
            '        return this.x * this.x + this.y * this.y;\n'
            '    }\n'
            '}\n'
            'var v = new Vec(3, 4);\n'
            'printf("n2=%d\\n", v.norm2());\n',
            'n2=25\n',
        ),
    ],
}

bad = {
    'racket64019': [
        '(displayln "missing #lang racket")\n',
        '#lang racket\n(match 1 [2 "two"])\n',
    ],
    'brachylog64019': [
        '"unclosed',
        '[1,2]=9',
    ],
    'sidef64019': [
        'say(10 / 0);',
        'var x = unknown_ident;',
    ],
    'xl64019': [
        'write "unterminated',
        'writeln missing_symbol 5',
    ],
    'arkscript64019': [
        '(let x 1)\n(set x 2)\n',
        '(puts (@ [1 2] 9))',
    ],
    'hugo64019': [
        'routine helper { print "no main" }',
        'routine main { print undefined_sym }',
    ],
    'objectscript64019': [
        'var x = 1 / 0;',
        'echo(missing_var);',
    ],
}


def _make_source(raw, code, lang_key):
    s = Source(code)
    s.raw = raw
    s.k = lang_key
    return s


def _esc_c(s, extra_hash=False):
    s = s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
    if extra_hash:
        s = s.replace('#', '\\#')
    return s


def _chunks(raw, size=16384):
    if not raw:
        return ['']
    return [raw[i : i + size] for i in range(0, len(raw), size)]


def emit_racket(raw):
    parts = ['#lang racket\n']
    for c in _chunks(raw):
        parts.append(f'(display "{_esc_c(c)}")\n')
    return _make_source(raw, ''.join(parts), 'racket64019')


def emit_brachylog(raw):
    cs = _chunks(raw)
    if len(cs) == 1:
        code = f'"{_esc_c(cs[0])}"w'
    else:
        code = '[' + ','.join(f'"{_esc_c(c)}"' for c in cs) + ']cw'
    return _make_source(raw, code, 'brachylog64019')


def emit_sidef(raw):
    parts = [f'print("{_esc_c(c, extra_hash=True)}");\n' for c in _chunks(raw)]
    return _make_source(raw, ''.join(parts), 'sidef64019')


def emit_xl(raw):
    parts = [f'write "{_esc_c(c)}"\n' for c in _chunks(raw)]
    return _make_source(raw, ''.join(parts), 'xl64019')


def emit_arkscript(raw):
    parts = [f'(puts "{_esc_c(c)}")\n' for c in _chunks(raw)]
    return _make_source(raw, ''.join(parts), 'arkscript64019')


def emit_hugo(raw):
    parts = ['routine main {\n']
    for c in _chunks(raw):
        esc = _esc_c(c).replace('^', '\\^')
        parts.append(f'    print "{esc}";\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'hugo64019')


def emit_objectscript(raw):
    parts = [f'echo("{_esc_c(c)}");\n' for c in _chunks(raw)]
    return _make_source(raw, ''.join(parts), 'objectscript64019')


wrap = {
    'racket64019': emit_racket,
    'brachylog64019': emit_brachylog,
    'sidef64019': emit_sidef,
    'xl64019': emit_xl,
    'arkscript64019': emit_arkscript,
    'hugo64019': emit_hugo,
    'objectscript64019': emit_objectscript,
}


def dyn(d, k=''):
    return d


def _split_chunks_js(s, n=4096):
    return [s[i : i + n] for i in range(0, len(s), n)] if s else ['']


def js_wrap(t):
    import json
    assert D in t
    if t == D:
        return 't'
    idx = t.index(D)
    pre, post = t[:idx], t[idx + len(D) :]
    pre_expr = '+'.join(json.dumps(c) for c in _split_chunks_js(pre))
    post_expr = '+'.join(json.dumps(c) for c in _split_chunks_js(post))
    return f'(({pre_expr})+t+({post_expr}))'


def py_wrap(t):
    assert D in t
    if t == D:
        return 't'
    idx = t.index(D)
    pre, post = t[:idx], t[idx + len(D) :]
    return f'({pre!r}+t+{post!r})'


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp64019a.py', k], tests[k], refs[k])
