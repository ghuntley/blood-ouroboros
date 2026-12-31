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


def emit_icm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'icm87014')


def emit_arvlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('arvlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'arvlang87014')


wrap = {
    'icm87014': emit_icm,
    'arvlang87014': emit_arvlang,
}


# --- Positive controls & negative checks ---

_ICM_CTRL_1 = """\
; Strings, arithmetic, and println
(println (+ "Hello " "World!"))
(println (+ 5 (- 7 2)))
(println (+ 10 20 30))
"""

_ICM_CTRL_2 = """\
; First-class functions, defunc, call, and disp
(defunc a [n] (+ n 1))
(defunc b [n] (- n 2))
(defunc add_func [fa fb n] (+ (fa n) (fb n)))
(println (add_func a b 10))
(println (call + 5 6))
(println (call (disp [+]) 5 6))
"""

_ICM_CTRL_3 = """\
; Lists, reference sharing vs cpy, set, and at
(let a [1 2 3])
(let b a)
(let c (cpy a))
(set (at a 0) 5)
(p a)
(p b)
(p c)
"""

_ICM_CTRL_4 = """\
; print without newline, list constructor, disp splat, and ref alias
(print 5 6 7)
(println "")
(print [5 6 7])
(println "")
(print (disp [5 6 7]))
(println "")
(let x 40)
(ref y x)
(set y (+ y 2))
(println x)
"""

_ARV_CTRL_1 = """\
// Recursive function, conditionals, and arithmetic
let f = fn(n) {
  if (n == 0) { 0 } else { f(n - 1) }
};
let sum_to = fn(n) {
  if (n == 0) { 0 } else { n + sum_to(n - 1) }
};
puts(f(25));
puts(sum_to(10));
"""

_ARV_CTRL_2 = """\
// Structured concurrency with scope, await for, spawn, maps, and arrays
let worker = fn(item) {
  let info = {"code": item * 10, "tag": "k"};
  info["code"] + 1
};
let xs = [1, 2, 3];
let out = scope (tasks: 20, steps: 5000) {
  await for x in xs { spawn worker(x) with [] }
};
puts(out);
"""

_ARV_CTRL_3 = """\
// Supervision collect, match ok/err, error(), and capability denial
let res = scope (supervise: "collect") {
  let t1 = spawn (fn() { 40 + 2 }()) with [];
  let t2 = spawn (fn() { error("boom") }()) with [];
  let t3 = spawn (fn() { getenv("HOME") }()) with [];
  let a = match await t1 {
    ok(v) => v,
    err(e) => 0
  };
  let b = match await t2 {
    ok(v) => "ok",
    err(e) => e["kind"] + ":" + e["message"]
  };
  let c = match await t3 {
    ok(v) => "ok",
    err(e) => e["kind"]
  };
  [a, b, c]
};
puts(res);
"""

_ARV_CTRL_4 = """\
// Restart supervision with closure snapshot, task IDs, and for-in loop
let res = scope (supervise: "collect") {
  let outer = spawn (fn() {
    scope (supervise: "restart", retries: 2, retry_on: ["user"]) {
      let x = 7;
      let t = spawn (fn() {
        puts("try=" + str(x));
        error("fail")
      }()) with [];
      x = 999;
      await t
    }
  }()) with [];
  match await outer {
    ok(v) => "ok",
    err(e) => e["kind"] + ":" + e["task"]
  }
};
let x = 7;
let snap = scope {
  let t = spawn (fn() { x * 6 }()) with [];
  x = 999;
  match await t {
    ok(v) => v,
    err(e) => -1
  }
};
let acc = 0;
for n in [1, 2, 3] {
  acc = acc + n;
}
puts(res);
puts(snap);
puts(acc);
"""


SPECS = {
    'icm87014': (
        'ICM',
        'Chill 0.3 Lisp-like S-expression language (defunc, call, let/ref/set, at, cpy, list/[...]/disp, +/-, print/println/p, ; comments) / CPython WASI',
        'https://github.com/Chill-Language/ICM',
        [
            (_ICM_CTRL_1, 'Hello World!\n10\n60\n'),
            (_ICM_CTRL_2, '19\n11\n11\n'),
            (_ICM_CTRL_3, '[5 2 3]\n[5 2 3]\n[1 2 3]\n'),
            (_ICM_CTRL_4, '567\n[5 6 7]\n567\n42\n'),
        ],
        [
            '(println missing_sym)\n',
            '(println "unclosed\n',
            '(+ "abc" 1)\n',
        ],
    ),
    'arvlang87014': (
        'arvlang',
        'Arv capability-scoped concurrent operational language (let, fn, if/else, for-in, scope, spawn/with/await, match ok/err, error, puts) / CPython WASI',
        'https://github.com/Delavalom/arvlang',
        [
            (_ARV_CTRL_1, '0\n55\n'),
            (_ARV_CTRL_2, '[11, 21, 31]\n'),
            (_ARV_CTRL_3, '[42, user:boom, capability]\n'),
            (_ARV_CTRL_4, 'try=7\ntry=7\ntry=7\nuser:root/0/0#3\n42\n6\n'),
        ],
        [
            'puts(getenv("HOME"));\n',
            'scope (steps: 5) { let f = fn(n) { if (n == 0) { 0 } else { f(n - 1) } }; puts(f(20)); }\n',
            'puts(undefined_var);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87014a.py', k], tests, ref)
